# your_app/consumers.py
'''import asyncio
import cv2
import numpy as np
import websockets
from channels.generic.websocket import AsyncWebsocketConsumer
import aiohttp
import base64

class VideoFeedConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        self.running = True
        asyncio.create_task(self.stream_video())

    async def disconnect(self, close_code):
        self.running = False

    async def stream_video(self):
        stream_url = 'http://100.81.76.81:8080//shot.jpg'  # use MJPEG frame snapshot
        async with aiohttp.ClientSession() as session:
            while self.running:
                async with session.get(stream_url) as resp:
                    if resp.status == 200:
                        frame_bytes = await resp.read()
                        frame_base64 = base64.b64encode(frame_bytes).decode('utf-8')
                        await self.send(frame_base64)
                await asyncio.sleep(0.1)'''

import asyncio
import cv2
import numpy as np
import aiohttp
import base64
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from ultralytics import YOLO

class VideoFeedConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        self.running = True
        self.model = YOLO("best.pt")  # load your gender detection model
        asyncio.create_task(self.stream_video())

    async def disconnect(self, close_code):
        self.running = False

    async def stream_video(self):
        stream_url = 'http://100.81.76.81:8080//shot.jpg'
        async with aiohttp.ClientSession() as session:
            while self.running:
                try:
                    async with session.get(stream_url) as resp:
                        if resp.status == 200:
                            # Decode image from stream
                            frame_bytes = await resp.read()
                            np_arr = np.frombuffer(frame_bytes, np.uint8)
                            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

                            # Perform YOLO detection
                            results = self.model(frame)[0]

                            # Initialize counters
                            male_count = 0
                            female_count = 0

                            # Draw results
                            for box in results.boxes:
                                x1, y1, x2, y2 = map(int, box.xyxy[0])
                                cls_id = int(box.cls[0])
                                label = results.names[cls_id]
                                conf = float(box.conf[0])

                                # Gender count logic
                                if "male" in label.lower():
                                    male_count += 1
                                elif "female" in label.lower():
                                    female_count += 1

                                # Draw box and label
                                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                                cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10),
                                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

                            # Convert frame to JPEG and base64
                            _, jpeg = cv2.imencode('.jpg', frame)
                            frame_base64 = base64.b64encode(jpeg).decode('utf-8')

                            # ✅ SEND JSON containing frame + gender counts
                            await self.send(json.dumps({
                                'frame': frame_base64,
                                'gender_stats': {
                                    'male': male_count,
                                    'female': female_count
                                }
                            }))

                    await asyncio.sleep(0.1)

                except Exception as e:
                    print("Error:", e)
                    await asyncio.sleep(1)
