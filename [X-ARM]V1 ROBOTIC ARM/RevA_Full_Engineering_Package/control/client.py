"""Laptop serial console. Opening a port/resetting a controller requires approval.
Default is OFFLINE model mode. No automatic arming or stationary assertion.
"""
import argparse,time,threading
from kinematics import fk,ik

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',help='Explicitly authorized serial port; omitted = offline')
    args=parser.parse_args()
    if not args.port:
        print('OFFLINE MOR-ARM. Commands: FK yaw shoulder elbow wrist; IK x y z pitch; QUIT')
        while True:
            try:
                words=input('> ').split()
                if not words:continue
                if words[0]=='QUIT':break
                if words[0]=='FK':print(fk(list(map(float,words[1:]))))
                elif words[0]=='IK':print(ik(*map(float,words[1:])))
                else:print('ERR COMMAND')
            except (ValueError,TypeError) as ex:print('ERR',ex)
            except EOFError:break
        return
    import serial
    stop=threading.Event();lock=threading.Lock()
    with serial.Serial(args.port,115200,timeout=.1,write_timeout=.2) as port:
        def send(text):
            with lock:port.write((text+'\n').encode('ascii'))
        def heartbeat():
            while not stop.wait(.25):send('PING')
        def receive():
            while not stop.is_set():
                reply=port.readline().decode('ascii',errors='replace').strip()
                if reply and reply!='OK PONG':print(reply)
        threads=[threading.Thread(target=f,daemon=True) for f in (heartbeat,receive)]
        for thread in threads:thread.start()
        try:
            while True:
                text=input('> ')
                if text=='QUIT':break
                if '\n' in text or len(text)>94:print('ERR LENGTH');continue
                send(text)
        except (EOFError,KeyboardInterrupt):pass
        finally:
            send('STOP');stop.set()
            for thread in threads:thread.join(timeout=1)
if __name__=='__main__':main()
