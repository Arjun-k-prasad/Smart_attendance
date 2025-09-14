import os
import cv2
import face_recognition
import pickle

def encode_new_student(student_name, dataset_path='dataset', encoding_file='encodings.pickle'):
    student_folder = os.path.join(dataset_path, student_name)
    if not os.path.exists(student_folder):
        print(f"[ERROR] Folder '{student_folder}' not found.")
        return

    new_encodings = []
    new_names = []

    for img_file in os.listdir(student_folder):
        img_path = os.path.join(student_folder, img_file)
        img = cv2.imread(img_path)
        if img is None:
            continue

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        boxes = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, boxes)

        for encoding in encodings:
            new_encodings.append(encoding)
            new_names.append(student_name)

    # Load existing encodings
    if os.path.exists(encoding_file):
        with open(encoding_file, "rb") as f:
            data = pickle.load(f)
        data["encodings"].extend(new_encodings)
        data["names"].extend(new_names)
    else:
        data = {"encodings": new_encodings, "names": new_names}

    # Save updated encodings
    with open(encoding_file, "wb") as f:
        pickle.dump(data, f)

    print(f"[INFO] Successfully added encodings for {student_name}.")

# ---- Main Execution ----
student = input("Enter new student name (must match folder name in dataset/): ").strip()
encode_new_student(student)


import os
import cv2
import face_recognition
import pickle

def is_valid_image(file_name):
    return file_name.lower().endswith(('.jpg', '.jpeg', '.png'))

def encode_new_student(student_name, dataset_path='dataset', encoding_file='encodings.pickle'):
    student_folder = os.path.join(dataset_path, student_name)
    if not os.path.exists(student_folder):
        print(f"[ERROR] Folder '{student_folder}' not found.")
        return

    new_encodings = []
    new_names = []

    print(f"[INFO] Encoding images for student: {student_name}")

    for img_file in os.listdir(student_folder):
        if not is_valid_image(img_file):
            continue

        img_path = os.path.join(student_folder, img_file)
        img = cv2.imread(img_path)
        if img is None:
            print(f"[WARNING] Could not read image: {img_file}")
            continue

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        boxes = face_recognition.face_locations(rgb)

        if len(boxes) != 1:
            print(f"[WARNING] Skipping {img_file}: Detected {len(boxes)} faces (expected 1)")
            continue

        encodings = face_recognition.face_encodings(rgb, boxes)

        if encodings:
            new_encodings.append(encodings[0])
            new_names.append(student_name)
            print(f"[INFO] Encoded {img_file}")
        else:
            print(f"[WARNING] Could not encode face in: {img_file}")

    if not new_encodings:
        print("[ERROR] No valid face encodings were found.")
        return

    # Load existing encodings
    if os.path.exists(encoding_file):
        with open(encoding_file, "rb") as f:
            data = pickle.load(f)
        data["encodings"].extend(new_encodings)
        data["names"].extend(new_names)
    else:
        data = {"encodings": new_encodings, "names": new_names}

    # Save updated encodings
    with open(encoding_file, "wb") as f:
        pickle.dump(data, f)

    print(f"[INFO] Successfully added {len(new_encodings)} encodings for {student_name}.")

# ---- Main Execution ----
student = input("Enter new student name (must match folder name in dataset/): ").strip()
encode_new_student(student)



# import os
# import cv2
# import face_recognition
# import pickle
# import argparse

# def is_valid_image(file_name):
#     """Check if file is a valid image format"""
#     return file_name.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff'))

# def encode_new_student(student_name, dataset_path='dataset', encoding_file='encodings.pickle'):
#     """
#     Encode faces for a new student and add to the existing encodings file
    
#     Args:
#         student_name (str): Name of the student (must match folder name)
#         dataset_path (str): Path to the dataset directory
#         encoding_file (str): Path to the encodings pickle file
#     """
#     student_folder = os.path.join(dataset_path, student_name)
    
#     # Check if student folder exists
#     if not os.path.exists(student_folder):
#         print(f"[ERROR] Folder '{student_folder}' not found.")
#         print(f"[INFO] Make sure the folder exists in '{dataset_path}' directory")
#         return False

#     # Check if folder has any images
#     image_files = [f for f in os.listdir(student_folder) if is_valid_image(f)]
#     if not image_files:
#         print(f"[ERROR] No valid image files found in '{student_folder}'")
#         print("[INFO] Supported formats: .jpg, .jpeg, .png, .bmp, .tiff")
#         return False

#     new_encodings = []
#     new_names = []
#     processed_count = 0
#     skipped_count = 0

#     print(f"[INFO] Encoding images for student: {student_name}")
#     print(f"[INFO] Found {len(image_files)} image files to process")

#     for img_file in image_files:
#         img_path = os.path.join(student_folder, img_file)
        
#         try:
#             # Load image
#             img = cv2.imread(img_path)
#             if img is None:
#                 print(f"[WARNING] Could not read image: {img_file}")
#                 skipped_count += 1
#                 continue

#             # Convert to RGB
#             rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
#             # Detect faces using HOG model for consistency with main system
#             boxes = face_recognition.face_locations(rgb, model="hog")

#             if len(boxes) == 0:
#                 print(f"[WARNING] No faces detected in: {img_file}")
#                 skipped_count += 1
#                 continue
#             elif len(boxes) > 1:
#                 print(f"[WARNING] Multiple faces detected in {img_file}: Using first face")

#             # Use the first (or only) face
#             encodings = face_recognition.face_encodings(rgb, boxes)

#             if encodings:
#                 new_encodings.append(encodings[0])
#                 new_names.append(student_name)
#                 processed_count += 1
#                 print(f"[INFO] Successfully encoded {img_file}")
#             else:
#                 print(f"[WARNING] Could not encode face in: {img_file}")
#                 skipped_count += 1

#         except Exception as e:
#             print(f"[ERROR] Error processing {img_file}: {e}")
#             skipped_count += 1
#             continue

#     # Check if we got any valid encodings
#     if not new_encodings:
#         print("[ERROR] No valid face encodings were found.")
#         print(f"[INFO] Processed: {processed_count}, Skipped: {skipped_count}")
#         return False

#     try:
#         # Load existing encodings or create new data structure
#         if os.path.exists(encoding_file):
#             print(f"[INFO] Loading existing encodings from {encoding_file}")
#             with open(encoding_file, "rb") as f:
#                 data = pickle.load(f)
            
#             # Verify data structure
#             if not isinstance(data, dict) or "encodings" not in data or "names" not in data:
#                 print("[ERROR] Invalid encodings file format")
#                 return False
                
#             original_count = len(data["encodings"])
#             data["encodings"].extend(new_encodings)
#             data["names"].extend(new_names)
#             print(f"[INFO] Added {len(new_encodings)} new encodings to existing {original_count} encodings")
#         else:
#             print(f"[INFO] Creating new encodings file: {encoding_file}")
#             data = {"encodings": new_encodings, "names": new_names}

#         # Save updated encodings
#         with open(encoding_file, "wb") as f:
#             pickle.dump(data, f)
            
#         print(f"[INFO] Successfully saved {len(data['encodings'])} total encodings to {encoding_file}")
#         print(f"[INFO] Added {len(new_encodings)} encodings for student '{student_name}'")
#         print(f"[INFO] Processed: {processed_count}, Skipped: {skipped_count}")
        
#         return True
        
#     except Exception as e:
#         print(f"[ERROR] Could not save encodings: {e}")
#         return False

# def list_students(dataset_path='dataset'):
#     """List all student folders in the dataset directory"""
#     if not os.path.exists(dataset_path):
#         print(f"[ERROR] Dataset directory '{dataset_path}' not found")
#         return []
    
#     students = [d for d in os.listdir(dataset_path) 
#                if os.path.isdir(os.path.join(dataset_path, d))]
    
#     if students:
#         print(f"[INFO] Found {len(students)} student folders:")
#         for i, student in enumerate(students, 1):
#             student_path = os.path.join(dataset_path, student)
#             image_count = len([f for f in os.listdir(student_path) 
#                              if is_valid_image(f)])
#             print(f"  {i}. {student} ({image_count} images)")
#     else:
#         print(f"[INFO] No student folders found in '{dataset_path}'")
    
#     return students

# def main():
#     parser = argparse.ArgumentParser(description='Add new student to face recognition system')
#     parser.add_argument('--student', type=str, help='Student name (must match folder name)')
#     parser.add_argument('--dataset', type=str, default='dataset', 
#                        help='Path to dataset directory (default: dataset)')
#     parser.add_argument('--encodings', type=str, default='encodings.pickle',
#                        help='Path to encodings file (default: encodings.pickle)')
#     parser.add_argument('--list', action='store_true',
#                        help='List all available student folders')
    
#     args = parser.parse_args()
    
#     # List students if requested
#     if args.list:
#         list_students(args.dataset)
#         return
    
#     # Get student name
#     if args.student:
#         student_name = args.student.strip()
#     else:
#         # Show available students first
#         print("\n" + "="*50)
#         print("Available student folders:")
#         print("="*50)
#         available_students = list_students(args.dataset)
        
#         if available_students:
#             print(f"\nEnter the name of the student to add (must match folder name exactly)")
#             print("Available options:", ", ".join(available_students))
        
#         student_name = input("\nEnter student name: ").strip()
    
#     if not student_name:
#         print("[ERROR] Student name cannot be empty")
#         return
    
#     # Encode the student
#     print(f"\n[INFO] Starting encoding process for student: {student_name}")
#     success = encode_new_student(student_name, args.dataset, args.encodings)
    
#     if success:
#         print(f"\n[SUCCESS] Student '{student_name}' has been successfully added to the system!")
#         print(f"[INFO] You can now run the face recognition system to detect this student.")
#     else:
#         print(f"\n[FAILED] Could not add student '{student_name}' to the system.")

# if __name__ == "__main__":
#     main()