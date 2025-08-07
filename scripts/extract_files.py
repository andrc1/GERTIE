#!/usr/bin/env python3

import pytsk3
import os
import sys

def extract_files_from_image(img_path, output_dir):
    """Extract files from Raspberry Pi image Linux partition"""
    
    # Open the image
    try:
        img = pytsk3.Img_Info(img_path)
        vol = pytsk3.Volume_Info(img)
    except Exception as e:
        print(f"Error opening image: {e}")
        return False
    
    # Find Linux partition
    linux_part = None
    for part in vol:
        if b'Linux' in part.desc:
            linux_part = part
            break
    
    if not linux_part:
        print("Linux partition not found")
        return False
    
    print(f"Found Linux partition at sector {linux_part.start}")
    
    # Open filesystem
    try:
        offset = linux_part.start * 512
        fs = pytsk3.FS_Info(img, offset=offset)
        print("Filesystem opened successfully")
    except Exception as e:
        print(f"Error opening filesystem: {e}")
        return False
    
    # Navigate to home directory
    try:
        root_dir = fs.open_dir(path="/")
        home_dir = fs.open_dir(path="/home")
        
        print("Looking for user directories in /home:")
        for entry in home_dir:
            if entry.info.name.name.decode() not in ['.', '..']:
                print(f"  Found user: {entry.info.name.name.decode()}")
                
                # Look for camera_system files in each user directory
                user_path = f"/home/{entry.info.name.name.decode()}"
                try:
                    user_dir = fs.open_dir(path=user_path)
                    for user_entry in user_dir:
                        filename = user_entry.info.name.name.decode()
                        if 'camera' in filename.lower() or 'gertie' in filename.lower():
                            print(f"    Found potential file: {filename}")
                            # Extract this file
                            extract_file(fs, user_path + "/" + filename, output_dir, filename)
                except:
                    pass
                    
    except Exception as e:
        print(f"Error navigating filesystem: {e}")
        return False
    
    return True

def extract_file(fs, file_path, output_dir, filename):
    """Extract a single file from the filesystem"""
    try:
        file_obj = fs.open(file_path)
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Read file content
        output_path = os.path.join(output_dir, filename)
        with open(output_path, 'wb') as out_file:
            data = file_obj.read_random(0, file_obj.info.meta.size)
            out_file.write(data)
            
        print(f"Extracted: {filename} -> {output_path}")
        
    except Exception as e:
        print(f"Error extracting {file_path}: {e}")

if __name__ == "__main__":
    img_path = "/Users/andrew1/Desktop/raspberrypi_backup.img"
    output_dir = "/Users/andrew1/Documents/GitHub/GERTIE"
    
    print("Starting file extraction from Raspberry Pi image...")
    success = extract_files_from_image(img_path, output_dir)
    
    if success:
        print("File extraction completed successfully!")
    else:
        print("File extraction failed!")
