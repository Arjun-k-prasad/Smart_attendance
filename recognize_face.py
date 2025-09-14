# #face-detection
# import face_recognition
# import cv2
# import pickle
# import numpy as np

# # Load known face encodings
# def load_encodings(file_path='encodings.pickle'):
#     try:
#         with open(file_path, 'rb') as f:
#             data = pickle.load(f)
#         return np.array(data['encodings']), np.array(data['names'])
#     except FileNotFoundError:
#         print(f"[ERROR] Encoding file '{file_path}' not found.")
#         exit()

# def recognize_face(encoding_file='encodings.pickle', tolerance=0.5):
#     known_encodings, known_names = load_encodings(encoding_file)

#     # Start video capture
#     video_capture = cv2.VideoCapture(0)
#     if not video_capture.isOpened():
#         print("[ERROR] Unable to open camera.")
#         return

#     print("[INFO] Press 'q' to quit.")
#     while True:
#         ret, frame = video_capture.read()
#         if not ret:
#             print("[ERROR] Failed to grab frame.")
#             break

#         # Convert frame to RGB and shrink for faster processing
#         small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
#         rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

#         # Detect face locations and encodings
#         face_locations = face_recognition.face_locations(rgb_small_frame)
#         face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

#         for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
#             distances = face_recognition.face_distance(known_encodings, face_encoding)
#             best_match_index = np.argmin(distances)
#             match_name = "Unknown"
#             confidence = 0.0

#             if distances[best_match_index] <= tolerance:
#                 match_name = known_names[best_match_index]
#                 confidence = 1.0 - distances[best_match_index]

#             # Scale coordinates back to original frame size
#             top *= 2
#             right *= 2
#             bottom *= 2
#             left *= 2

#             # Draw rectangle and label
#             cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
#             label = f"{match_name} ({confidence:.2f})" if match_name != "Unknown" else "Unknown"
#             cv2.rectangle(frame, (left, bottom - 25), (right, bottom), (0, 255, 0), cv2.FILLED)
#             cv2.putText(frame, label, (left + 6, bottom - 6),
#                         cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)

#         # Display the result
#         cv2.putText(frame, "Press 'q' to quit", (10, 30),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#         cv2.imshow('Face Recognition', frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     print("[INFO] Exiting...")
#     video_capture.release()
#     cv2.destroyAllWindows()

# if __name__ == "__main__":
#     recognize_face('encodings.pickle', tolerance=0.4)










#liveness
# import face_recognition
# import cv2
# import numpy as np
# import pickle
# from scipy.spatial import distance as dist
# import time

# # Constants for blink detection
# EYE_AR_THRESH = 0.2  # Eye aspect ratio threshold to consider as blink
# EYE_AR_CONSEC_FRAMES = 2  # Number of consecutive frames to register as blink
# LIVENESS_TIMEOUT = 10.0  # Time in seconds to wait for a blink before marking as fake
# MIN_BLINKS_FOR_LIVE = 1  # Minimum blinks required to be considered live

# def eye_aspect_ratio(eye):
#     """Compute the eye aspect ratio for blink detection"""
#     # Compute the Euclidean distances between the two sets of vertical eye landmarks
#     A = dist.euclidean(eye[1], eye[5])
#     B = dist.euclidean(eye[2], eye[4])
#     # Compute the Euclidean distance between the horizontal eye landmarks
#     C = dist.euclidean(eye[0], eye[3])
#     # Compute the eye aspect ratio
#     return (A + B) / (2.0 * C)

# def draw_eye_landmarks(frame, eye_points, color=(255, 255, 255), thickness=1):
#     """Draw eye landmarks on the frame"""
#     if len(eye_points) >= 6:
#         # Draw eye contour
#         eye_hull = cv2.convexHull(np.array(eye_points, dtype=np.int32))
#         cv2.drawContours(frame, [eye_hull], -1, color, thickness)
        
#         # Draw individual eye points
#         for point in eye_points:
#             cv2.circle(frame, tuple(point), 2, color, -1)

# def draw_eye_info(frame, name, data, face_location):
#     """Draw eye aspect ratio and blink information"""
#     top, right, bottom, left = face_location
    
#     # Calculate position for eye info (above the face box)
#     info_y = max(10, top - 80)
    
#     # Display eye aspect ratio
#     if data['ear_history']:
#         current_ear = data['ear_history'][-1]
#         cv2.putText(frame, f"EAR: {current_ear:.3f}", 
#                    (left, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
#     # Display blink status
#     blink_status = "BLINKING" if data['blink_frames'] > 0 else "OPEN"
#     cv2.putText(frame, f"Eyes: {blink_status}", 
#                (left, info_y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
#     # Display total blinks detected
#     cv2.putText(frame, f"Blinks: {data.get('total_blinks', 0)}", 
#                (left, info_y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
#     # Display liveness status
#     live_status = "LIVE" if data['live'] else "CHECKING..."
#     if not data['live'] and data.get('first_detection_time'):
#         elapsed = time.time() - data['first_detection_time']
#         if elapsed > LIVENESS_TIMEOUT:
#             live_status = "FAKE"
#     cv2.putText(frame, f"Status: {live_status}", 
#                (left, info_y + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

# def realtime_face_recognition(encoding_file='encodings.pickle', tolerance=0.5):
#     # Load the known faces and embeddings
#     print("[INFO] Loading encodings...")
#     try:
#         with open(encoding_file, "rb") as f:
#             data = pickle.load(f)
#         known_encodings = np.array(data["encodings"])
#         known_names = np.array(data["names"])
#     except FileNotFoundError:
#         print(f"[ERROR] Encoding file '{encoding_file}' not found!")
#         return
    
#     # Initialize video capture
#     video_capture = cv2.VideoCapture(0)
#     if not video_capture.isOpened():
#         print("[ERROR] Could not open video capture!")
#         return
    
#     print("[INFO] Starting webcam. Press 'q' to quit...")
    
#     # Dictionaries to track face information
#     face_trackers = {}  # name -> face tracking data
    
#     while True:
#         ret, frame = video_capture.read()
#         if not ret:
#             print("[ERROR] Failed to capture frame!")
#             break
        
#         # Convert to RGB and resize for faster processing
#         small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
#         rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
#         # Find face locations, encodings and landmarks
#         face_locations = face_recognition.face_locations(rgb_small_frame, model='hog')
#         face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
#         face_landmarks = face_recognition.face_landmarks(rgb_small_frame, face_locations)
        
#         # Reset live status for current frame
#         current_frame_faces = []
#         current_time = time.time()
        
#         for (face_encoding, face_location, landmarks) in zip(face_encodings, face_locations, face_landmarks):
#             # Find the best match
#             distances = face_recognition.face_distance(known_encodings, face_encoding)
#             best_match_index = np.argmin(distances)
            
#             name = "Unknown"
#             confidence = 0
#             if distances[best_match_index] <= tolerance:
#                 name = known_names[best_match_index]
#                 confidence = 1 - distances[best_match_index]
            
#             current_frame_faces.append(name)
            
#             # Initialize face tracker if new
#             if name not in face_trackers:
#                 face_trackers[name] = {
#                     'location': face_location,
#                     'confidence': confidence,
#                     'live': False,
#                     'ear_history': [],
#                     'blink_frames': 0,
#                     'total_blinks': 0,
#                     'eye_landmarks': {'left_eye': [], 'right_eye': []},
#                     'first_detection_time': current_time,
#                     'last_seen_time': current_time,
#                     'consecutive_no_blink_frames': 0
#                 }
#             else:
#                 # Update location, confidence and last seen time
#                 face_trackers[name]['location'] = face_location
#                 face_trackers[name]['confidence'] = confidence
#                 face_trackers[name]['last_seen_time'] = current_time
            
#             # Eye blink detection and landmark tracking
#             left_eye = landmarks.get('left_eye', [])
#             right_eye = landmarks.get('right_eye', [])
            
#             if left_eye and right_eye:
#                 # Store scaled eye landmarks for drawing
#                 face_trackers[name]['eye_landmarks']['left_eye'] = [(x*2, y*2) for x, y in left_eye]
#                 face_trackers[name]['eye_landmarks']['right_eye'] = [(x*2, y*2) for x, y in right_eye]
                
#                 # Calculate eye aspect ratio for both eyes
#                 left_ear = eye_aspect_ratio(left_eye)
#                 right_ear = eye_aspect_ratio(right_eye)
#                 ear = (left_ear + right_ear) / 2.0
                
#                 # Store EAR history (last 10 frames for better smoothing)
#                 face_trackers[name]['ear_history'].append(ear)
#                 if len(face_trackers[name]['ear_history']) > 10:
#                     face_trackers[name]['ear_history'] = face_trackers[name]['ear_history'][-10:]
                
#                 # Improved blink detection
#                 if ear < EYE_AR_THRESH:
#                     face_trackers[name]['blink_frames'] += 1
#                     face_trackers[name]['consecutive_no_blink_frames'] = 0
#                 else:
#                     # If eyes were closed long enough, register as blink
#                     if face_trackers[name]['blink_frames'] >= EYE_AR_CONSEC_FRAMES:
#                         face_trackers[name]['total_blinks'] += 1
#                         print(f"[DEBUG] Blink detected for {name}! Total blinks: {face_trackers[name]['total_blinks']}")
                        
#                         # Once a blink is detected, the person is considered LIVE
#                         if face_trackers[name]['total_blinks'] >= MIN_BLINKS_FOR_LIVE:
#                             face_trackers[name]['live'] = True
#                             print(f"[DEBUG] {name} is now marked as LIVE!")
                    
#                     face_trackers[name]['blink_frames'] = 0
#                     face_trackers[name]['consecutive_no_blink_frames'] += 1
                
#                 # Additional check: if no blinks detected for too long, but eye movement is detected
#                 # This helps with cases where the threshold might be too strict
#                 if len(face_trackers[name]['ear_history']) >= 5:
#                     ear_variance = np.var(face_trackers[name]['ear_history'][-5:])
#                     # If there's significant eye movement variation, it's likely a live person
#                     if ear_variance > 0.001 and not face_trackers[name]['live']:
#                         # Check if eyes are moving naturally (not just noise)
#                         ear_changes = np.diff(face_trackers[name]['ear_history'][-5:])
#                         if np.any(np.abs(ear_changes) > 0.02):  # Significant eye movement
#                             face_trackers[name]['live'] = True
#                             print(f"[DEBUG] {name} marked as LIVE due to natural eye movement!")
        
#         # Clean up old face trackers (faces not seen for more than 2 seconds)
#         for name in list(face_trackers.keys()):
#             if name not in current_frame_faces:
#                 if current_time - face_trackers[name]['last_seen_time'] > 2.0:
#                     del face_trackers[name]
        
#         # Display results
#         for name, data in face_trackers.items():
#             # Scale back up face locations
#             top, right, bottom, left = data['location']
#             top *= 2; right *= 2; bottom *= 2; left *= 2
            
#             # Determine live status with timeout
#             is_live = data['live']
#             if not is_live and data.get('first_detection_time'):
#                 elapsed = current_time - data['first_detection_time']
#                 if elapsed > LIVENESS_TIMEOUT:
#                     is_live = False  # Mark as fake after timeout
#                 else:
#                     # Still checking, use yellow color
#                     color = (0, 255, 255)  # Yellow for checking
            
#             # Draw box and label with different colors for live/fake/checking
#             if data['live']:
#                 color = (0, 255, 0)  # Green for LIVE
#                 status = "LIVE"
#             elif data.get('first_detection_time') and (current_time - data['first_detection_time']) > LIVENESS_TIMEOUT:
#                 color = (0, 0, 255)  # Red for FAKE
#                 status = "FAKE"
#             else:
#                 color = (0, 255, 255)  # Yellow for CHECKING
#                 status = "CHECKING"
            
#             cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
#             cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
#             font = cv2.FONT_HERSHEY_DUPLEX
#             confidence_text = f"({data['confidence']:.2f})" if name != "Unknown" else ""
#             cv2.putText(frame, f"{name} {status} {confidence_text}", 
#                        (left + 6, bottom - 6), font, 0.8, (255, 255, 255), 1)
            
#             # Draw eye landmarks with dynamic colors
#             if data['blink_frames'] > 0:
#                 eye_color = (0, 255, 255)  # Yellow when blinking
#             elif data['live']:
#                 eye_color = (0, 255, 0)    # Green when live
#             else:
#                 eye_color = (255, 255, 255)  # White when checking
            
#             if data['eye_landmarks']['left_eye']:
#                 draw_eye_landmarks(frame, data['eye_landmarks']['left_eye'], eye_color, 2)
            
#             if data['eye_landmarks']['right_eye']:
#                 draw_eye_landmarks(frame, data['eye_landmarks']['right_eye'], eye_color, 2)
            
#             # Draw eye information
#             draw_eye_info(frame, name, data, (top, right, bottom, left))
            
#             # Draw EAR visualization bar
#             if data['ear_history']:
#                 current_ear = data['ear_history'][-1]
#                 bar_x = right + 10
#                 bar_y = top + 20
#                 bar_height = 100
#                 bar_width = 15
                
#                 # Background bar
#                 cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (50, 50, 50), -1)
                
#                 # Threshold line
#                 thresh_y = int(bar_y + bar_height * (1 - EYE_AR_THRESH / 0.6))
#                 cv2.line(frame, (bar_x, thresh_y), (bar_x + bar_width, thresh_y), (0, 0, 255), 2)
                
#                 # Current EAR level
#                 current_y = int(bar_y + bar_height * (1 - min(current_ear, 0.6) / 0.6))
#                 bar_color = (0, 255, 0) if current_ear > EYE_AR_THRESH else (0, 0, 255)
#                 cv2.rectangle(frame, (bar_x, current_y), (bar_x + bar_width, bar_y + bar_height), bar_color, -1)
                
#                 # Add EAR value text
#                 cv2.putText(frame, f"{current_ear:.2f}", (bar_x + bar_width + 5, bar_y + 10), 
#                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
#         # Add instructions
#         cv2.putText(frame, "Press 'q' to quit", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#         cv2.putText(frame, "Blink to prove liveness", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
#         cv2.imshow('Face Recognition with Liveness Detection', frame)
        
#         # Break loop if 'q' is pressed
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break
    
#     print("[INFO] Cleaning up...")
#     video_capture.release()
#     cv2.destroyAllWindows()

# if __name__ == "__main__":
#     realtime_face_recognition(
#         encoding_file="encodings.pickle",
#         tolerance=0.4
#     )





import face_recognition
import cv2
import numpy as np
import pickle
from scipy.spatial import distance as dist
import time

EYE_AR_THRESH = 0.2
EYE_AR_CONSEC_FRAMES = 2
LIVENESS_TIMEOUT = 10.0
MIN_BLINKS_FOR_LIVE = 1

def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

def draw_eye_landmarks(frame, eye_points, color=(255, 255, 255), thickness=1):
    if len(eye_points) >= 6:
        eye_hull = cv2.convexHull(np.array(eye_points, dtype=np.int32))
        cv2.drawContours(frame, [eye_hull], -1, color, thickness)
        for point in eye_points:
            cv2.circle(frame, tuple(point), 2, color, -1)

def draw_eye_info(frame, name, data, face_location):
    top, right, bottom, left = face_location
    info_y = max(10, top - 80)
    if data['ear_history']:
        current_ear = data['ear_history'][-1]
        cv2.putText(frame, f"EAR: {current_ear:.3f}", (left, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    blink_status = "BLINKING" if data['blink_frames'] > 0 else "OPEN"
    cv2.putText(frame, f"Eyes: {blink_status}", (left, info_y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cv2.putText(frame, f"Blinks: {data.get('total_blinks', 0)}", (left, info_y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    live_status = "LIVE" if data['live'] else "CHECKING..."
    if not data['live'] and data.get('first_detection_time'):
        elapsed = time.time() - data['first_detection_time']
        if elapsed > LIVENESS_TIMEOUT:
            live_status = "FAKE"
    cv2.putText(frame, f"Status: {live_status}", (left, info_y + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

def realtime_face_recognition(encoding_file='encodings.pickle', tolerance=0.5):
    try:
        with open(encoding_file, "rb") as f:
            data = pickle.load(f)
        known_encodings = np.array(data["encodings"])
        known_names = np.array(data["names"])
    except FileNotFoundError:
        print(f"[ERROR] Encoding file '{encoding_file}' not found!")
        return

    video_capture = cv2.VideoCapture(0)
    if not video_capture.isOpened():
        print("[ERROR] Could not open video capture!")
        return

    face_trackers = {}
    
    while True:
        ret, frame = video_capture.read()
        if not ret:
            break

        small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small_frame, model='hog')
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        face_landmarks = face_recognition.face_landmarks(rgb_small_frame, face_locations)

        current_frame_faces = []
        current_time = time.time()

        for (face_encoding, face_location, landmarks) in zip(face_encodings, face_locations, face_landmarks):
            distances = face_recognition.face_distance(known_encodings, face_encoding)
            best_match_index = np.argmin(distances)

            name = "Unknown"
            confidence = 0
            if distances[best_match_index] <= tolerance:
                name = known_names[best_match_index]
                confidence = 1 - distances[best_match_index]

            current_frame_faces.append(name)

            if name not in face_trackers:
                face_trackers[name] = {
                    'location': face_location,
                    'confidence': confidence,
                    'live': False,
                    'ear_history': [],
                    'blink_frames': 0,
                    'total_blinks': 0,
                    'eye_landmarks': {'left_eye': [], 'right_eye': []},
                    'first_detection_time': current_time,
                    'last_seen_time': current_time,
                    'consecutive_no_blink_frames': 0
                }
            else:
                face_trackers[name]['location'] = face_location
                face_trackers[name]['confidence'] = confidence
                face_trackers[name]['last_seen_time'] = current_time

            left_eye = landmarks.get('left_eye', [])
            right_eye = landmarks.get('right_eye', [])

            if left_eye and right_eye:
                face_trackers[name]['eye_landmarks']['left_eye'] = [(x*2, y*2) for x, y in left_eye]
                face_trackers[name]['eye_landmarks']['right_eye'] = [(x*2, y*2) for x, y in right_eye]

                left_ear = eye_aspect_ratio(left_eye)
                right_ear = eye_aspect_ratio(right_eye)
                ear = (left_ear + right_ear) / 2.0

                face_trackers[name]['ear_history'].append(ear)
                if len(face_trackers[name]['ear_history']) > 10:
                    face_trackers[name]['ear_history'] = face_trackers[name]['ear_history'][-10:]

                if ear < EYE_AR_THRESH:
                    face_trackers[name]['blink_frames'] += 1
                    face_trackers[name]['consecutive_no_blink_frames'] = 0
                else:
                    if face_trackers[name]['blink_frames'] >= EYE_AR_CONSEC_FRAMES:
                        face_trackers[name]['total_blinks'] += 1
                        if face_trackers[name]['total_blinks'] >= MIN_BLINKS_FOR_LIVE:
                            face_trackers[name]['live'] = True
                    face_trackers[name]['blink_frames'] = 0
                    face_trackers[name]['consecutive_no_blink_frames'] += 1

        for name in list(face_trackers.keys()):
            if name not in current_frame_faces:
                if current_time - face_trackers[name]['last_seen_time'] > 2.0:
                    del face_trackers[name]

        for name, data in face_trackers.items():
            top, right, bottom, left = data['location']
            top *= 2; right *= 2; bottom *= 2; left *= 2

            is_live = data['live']
            if not is_live and data.get('first_detection_time'):
                elapsed = current_time - data['first_detection_time']
                if elapsed > LIVENESS_TIMEOUT:
                    is_live = False
                    color = (0, 0, 255)
                    status = "FAKE"
                else:
                    color = (0, 255, 255)
                    status = "CHECKING"
            else:
                color = (0, 255, 0)
                status = "LIVE"

            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            confidence_text = f"({data['confidence']:.2f})" if name != "Unknown" else ""
            cv2.putText(frame, f"{name} {status} {confidence_text}", (left + 6, bottom - 6), font, 0.8, (255, 255, 255), 1)

            eye_color = (0, 255, 255) if data['blink_frames'] > 0 else (0, 255, 0) if data['live'] else (255, 255, 255)

            if data['eye_landmarks']['left_eye']:
                draw_eye_landmarks(frame, data['eye_landmarks']['left_eye'], eye_color, 2)
            if data['eye_landmarks']['right_eye']:
                draw_eye_landmarks(frame, data['eye_landmarks']['right_eye'], eye_color, 2)

            draw_eye_info(frame, name, data, (top, right, bottom, left))

            if data['ear_history']:
                current_ear = data['ear_history'][-1]
                bar_x = right + 10
                bar_y = top + 20
                bar_height = 100
                bar_width = 15
                cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (50, 50, 50), -1)
                thresh_y = int(bar_y + bar_height * (1 - EYE_AR_THRESH / 0.6))
                cv2.line(frame, (bar_x, thresh_y), (bar_x + bar_width, thresh_y), (0, 0, 255), 2)
                current_y = int(bar_y + bar_height * (1 - min(current_ear, 0.6) / 0.6))
                bar_color = (0, 255, 0) if current_ear > EYE_AR_THRESH else (0, 0, 255)
                cv2.rectangle(frame, (bar_x, current_y), (bar_x + bar_width, bar_y + bar_height), bar_color, -1)
                cv2.putText(frame, f"{current_ear:.2f}", (bar_x + bar_width + 5, bar_y + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        cv2.putText(frame, "Press 'q' to quit", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, "Blink to prove liveness", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.imshow('Face Recognition with Liveness Detection', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    realtime_face_recognition(
        encoding_file="encodings.pickle",
        tolerance=0.4
    )
