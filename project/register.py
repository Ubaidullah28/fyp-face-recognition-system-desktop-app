
# register.py

import os
import time
import cv2

from config import DATASET_DIR
from models import create_student, create_employee, save_embedding, cleanup_orphaned_embeddings
from recognition import recognize


def _ensure_dataset_folder(person_type):
    folder = os.path.join(DATASET_DIR, person_type)
    os.makedirs(folder, exist_ok=True)
    return folder


def _save_face_image(person_type, person_id, image, bbox=None):
    """Save full original image without cropping"""
    folder = _ensure_dataset_folder(person_type)
    filename = f"{person_type}_{person_id}_{int(time.time() * 1000)}.jpg"
    path = os.path.join(folder, filename)
    cv2.imwrite(path, image)
    return path


def _create_person(person_type, name, code, email=None):
    if person_type == "student":
        return create_student(name, code, email)
    return create_employee(name, code, email)


def _is_duplicate_face(emb, threshold=0.38):
    person_type, person_id, score = recognize(emb, threshold)
    return person_type is not None


def register_face_from_images(face_engine, person_type, name, code, image_paths, email=None):
    # Clean up orphaned embeddings before registration
    cleanup_orphaned_embeddings()

    faces = []
    for image_path in image_paths:
        # image = cv2.imread(image_path)
    
        # support both path and frame
        if isinstance(image_path, str):
            image = cv2.imread(image_path)
        else:
            image = image_path


        if image is None:
            return False, f"Unable to read image: {os.path.basename(image_path)}"

        face = face_engine.get_best_face(image)
        if face is None:
            return False, f"No face found in {os.path.basename(image_path)}"

        emb = face.normed_embedding
        if _is_duplicate_face(emb):
            return False, f"Face in {os.path.basename(image_path)} is already registered."

        faces.append((image, face, emb))

    person_id = _create_person(person_type, name, code, email)

    for image, face, emb in faces:
        save_embedding(person_type, person_id, emb)
        _save_face_image(person_type, person_id, image)

    return True, person_id


def register_face_from_image(face_engine, person_type, name, code, image_path, email=None):
    return register_face_from_images(face_engine, person_type, name, code, [image_path], email)


def register_face_from_frame(face_engine, person_type, name, code, frame, email=None):
    # Clean up orphaned embeddings before registration
    cleanup_orphaned_embeddings()

    if frame is None:
        return False, "No camera frame available."

    face = face_engine.get_best_face(frame)
    if face is None:
        return False, "No face found in the camera frame."

    emb = face.normed_embedding
    if _is_duplicate_face(emb):
        return False, "This face is already registered."

    person_id = _create_person(person_type, name, code, email)
    save_embedding(person_type, person_id, emb)
    _save_face_image(person_type, person_id, frame)
    return True, person_id

