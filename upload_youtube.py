import os
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from shorts import validate_audio, run

def main():
    video=Path('pilot_output/fruit-pilot.mp4')
    validate_audio(video)
    run('ffmpeg','-v','error','-i',str(video),'-f','null','-')
    credentials=Credentials(None,refresh_token=os.environ['YOUTUBE_REFRESH_TOKEN'],token_uri='https://oauth2.googleapis.com/token',client_id=os.environ['YOUTUBE_CLIENT_ID'],client_secret=os.environ['YOUTUBE_CLIENT_SECRET'],scopes=['https://www.googleapis.com/auth/youtube.upload'])
    service=build('youtube','v3',credentials=credentials)
    result=service.videos().insert(part='snippet,status',body={'snippet':{'title':'La manzana y el plátano aprenden a compartir #Shorts','description':'Historia infantil original sobre compartir.','categoryId':'27'},'status':{'privacyStatus':'private','selfDeclaredMadeForKids':True}},media_body=MediaFileUpload(str(video),mimetype='video/mp4',resumable=True)).execute()
    print('Video ID:',result['id'])

if __name__=='__main__': main()
