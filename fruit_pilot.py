import json, math, subprocess, tempfile, wave, struct
from pathlib import Path
from PIL import Image, ImageDraw
from shorts import validate_audio, run

def main():
    story=json.loads(Path('content_infantil.json').read_text())[0]
    out=Path('pilot_output'); out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        run('espeak-ng','-v','es','-s','140','-w',str(p/'voice.wav'),' '.join(story['sentences']))
        duration=validate_audio(p/'voice.wav')
        rate=22050
        with wave.open(str(p/'music.wav'),'wb') as w:
            w.setparams((1,2,rate,0,'NONE','not compressed'))
            notes=[261.63,329.63,392,329.63,293.66,349.23,440,349.23]
            w.writeframes(b''.join(struct.pack('<h',int(1800*math.sin(2*math.pi*notes[int(i/rate*2)%8]*i/rate)*math.sin(math.pi*((i/rate*2)%1))**2)) for i in range(int(rate*duration))))
        cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size','540x960','-framerate','24','-i','-','-i',str(p/'voice.wav'),'-i',str(p/'music.wav'),'-filter_complex','[1:a][2:a]amix=inputs=2:duration=first[a]','-map','0:v','-map','[a]','-vf','scale=1080:1920','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',str(p/'pilot.mp4')]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for frame in range(math.ceil(duration*24)):
            t=frame/24
            im=Image.new('RGB',(540,960),'#bceaff'); d=ImageDraw.Draw(im)
            d.ellipse((-200,650,740,1150),fill='#91d96b')
            d.ellipse((420,55,500,135),fill='#ffe270')
            for x,color,phase in [(155,'#ef4848',0),(385,'#ffd34c',2)]:
                y=480+int(22*math.sin(t*4+phase))
                d.line((x,y-90,x+8,y-125),fill='#795548',width=12)
                d.ellipse((x+5,y-125,x+50,y-102),fill='#3eaa58')
                if phase==0:
                    d.ellipse((x-85,y-95,x+85,y+95),fill=color)
                else:
                    d.arc((x-100,y-130,x+100,y+95),20,160,fill=color,width=85)
                for ex in (x-26,x+26):
                    d.ellipse((ex-12,y-20,ex+12,y+10),fill='white')
                    d.ellipse((ex-5,y-12,ex+5,y+4),fill='#302b32')
                d.arc((x-25,y+10,x+25,y+45),0,180,fill='#302b32',width=5)
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError('Render failed')
        validate_audio(p/'pilot.mp4')
        run('ffmpeg','-v','error','-i',str(p/'pilot.mp4'),'-f','null','-')
        (out/'fruit-pilot.mp4').write_bytes((p/'pilot.mp4').read_bytes())

if __name__=='__main__': main()
