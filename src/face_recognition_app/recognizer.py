import os
import sys
from typing import List, Tuple

import cv2 as cv
import face_recognition as fr
import numpy as np

from .config import Settings, load_settings
from .helpers import face_confidence

BoundingBox = Tuple[int, int, int, int]


class FaceRecognition:
    """Real-time webcam face recognition using the face_recognition library."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or load_settings()
        self.face_locations: List[BoundingBox] = []
        self.face_encodings: List[np.ndarray] = []
        self.face_names: List[str] = []
        self.known_face_encodings: List[np.ndarray] = []
        self.known_face_names: List[str] = []
        self.process_current_frame = True
        self._encode_known_faces()

    def _encode_known_faces(self) -> None:
        faces_dir = self.settings.faces_dir
        if not os.path.isdir(faces_dir):
            raise FileNotFoundError(f"Faces directory not found: {faces_dir}")

        for image_name in os.listdir(faces_dir):
            image_path = os.path.join(faces_dir, image_name)
            face_image = fr.load_image_file(image_path)
            encodings = fr.face_encodings(face_image)
            if not encodings:
                print(f"Warning: no face detected in {image_name}, skipping.")
                continue

            self.known_face_encodings.append(encodings[0])
            self.known_face_names.append(os.path.splitext(image_name)[0])

        print(f"Loaded known faces: {self.known_face_names}")

    def _identify_faces(self) -> None:
        self.face_names = []
        for face_encoding in self.face_encodings:
            name = "Unknown"
            confidence = "Unknown"

            if self.known_face_encodings:
                distances = fr.face_distance(self.known_face_encodings, face_encoding)
                best_match_index = int(np.argmin(distances))
                matches = fr.compare_faces(
                    self.known_face_encodings,
                    face_encoding,
                    tolerance=self.settings.match_threshold,
                )
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]
                    confidence = face_confidence(
                        distances[best_match_index],
                        self.settings.match_threshold,
                    )

            self.face_names.append(f"{name} ({confidence})")

    def _draw_annotations(self, frame: np.ndarray) -> None:
        scale = int(round(1 / self.settings.frame_scale))
        for (top, right, bottom, left), name in zip(self.face_locations, self.face_names):
            top, right, bottom, left = (
                top * scale,
                right * scale,
                bottom * scale,
                left * scale,
            )
            cv.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
            cv.rectangle(frame, (left, bottom - 35), (right, bottom), (0, 0, 255), cv.FILLED)
            cv.putText(
                frame,
                name,
                (left + 6, bottom - 6),
                cv.FONT_HERSHEY_DUPLEX,
                0.8,
                (255, 255, 255),
                1,
            )

    def run(self) -> None:
        video_capture = cv.VideoCapture(self.settings.camera_index)
        if not video_capture.isOpened():
            sys.exit("Video source not found...")

        try:
            while True:
                ret, frame = video_capture.read()
                if not ret:
                    break

                if self.process_current_frame:
                    small_frame = cv.resize(
                        frame,
                        (0, 0),
                        fx=self.settings.frame_scale,
                        fy=self.settings.frame_scale,
                    )
                    rgb_small_frame = cv.cvtColor(small_frame, cv.COLOR_BGR2RGB)

                    self.face_locations = fr.face_locations(rgb_small_frame)
                    self.face_encodings = fr.face_encodings(
                        rgb_small_frame, self.face_locations
                    )
                    self._identify_faces()

                self.process_current_frame = not self.process_current_frame

                self._draw_annotations(frame)
                cv.imshow("Face Recognition", frame)

                if cv.waitKey(1) == ord("q"):
                    break
        finally:
            video_capture.release()
            cv.destroyAllWindows()
