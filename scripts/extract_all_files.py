#!/usr/bin/env python3

import pytsk3
import os
import sys

def extract_directory_recursive(fs, dir_path, output_dir, max_depth=3, current_depth=0):
    """Recursively extract directory contents"""
    if current_depth >= max_depth:
        return
    
    try:
        directory = fs.open_dir(path=dir_path)
        
        for entry in directory:
            if entry.info.name.name in [b'.', b'..']:
                continue
                
            filename = entry.info.name.name.decode('utf-8', errors='ignore')
            full_path = f"{dir_path}/{filename}" if dir_path != "/" else f"/{filename}"
            
            # Create local output path
            rel_path = full_path[1:] if full_path.startswith('/') else full_path
            local_path = os.path.join(output_dir, rel_path)
            
            if entry.info.meta.type == pytsk3.TSK_FS_META_TYPE_DIR:
                # It's a directory
                print(f"📁 Creating directory: {rel_path}")
                os.makedirs(local_path, exist_ok=True)
                # Recurse into subdirectory
                extract_directory_recursive(fs, full_path, output_dir, max_depth, current_depth + 1)
            else:
                # It's a file
                try:
                    if entry.info.meta.size > 0:
                        print(f"📄 Extracting file: {rel_path} ({entry.info.meta.size} bytes)")
                        
                        # Create parent directory if needed
                        os.makedirs(os.path.dirname(local_path), exist_ok=True)
                        
                        # Open and read the file
                        file_obj = fs.open(full_path)
                        
                        with open(local_path, 'wb') as out_file:
                            # Read file in chunks
                            offset = 0
                            while offset < entry.info.meta.size:
                                chunk_size = min(65536, entry.info.meta.size - offset)
                                try:
                                    data = file_obj.read_random(offset, chunk_size)
                                    if not data:
                                        break
                                    out_file.write(data)
                                    offset += len(data)
                                except:
                                    break
                                    
                except Exception as e:
                    print(f"⚠️  Error extracting {full_path}: {e}")
                    
    except Exception as e:
        print(f"⚠️  Error reading directory {dir_path}: {e}")

def extract_user_files(img_path, output_dir):
    """Extract user files from Raspberry Pi image"""
    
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
    
    try:
        offset = linux_part.start * 512
        fs = pytsk3.FS_Info(img, offset=offset)
        print("Filesystem opened successfully")
    except Exception as e:
        print(f"Error opening filesystem: {e}")
        return False
    
    # Extract user home directories
    try:
        print("\nExtracting user home directories...")
        home_dir = fs.open_dir(path="/home")
        
        for entry in home_dir:
            if entry.info.name.name in [b'.', b'..']:
                continue
                
            username = entry.info.name.name.decode()
            print(f"\n👤 Found user: {username}")
            
            # Extract entire user directory
            user_path = f"/home/{username}"
            user_output = os.path.join(output_dir, "home", username)
            os.makedirs(user_output, exist_ok=True)
            
            extract_directory_recursive(fs, user_path, user_output, max_depth=4)
            
    except Exception as e:
        print(f"Error extracting home directories: {e}")
    
    # Also extract some system directories that might contain project files
    system_dirs = [
        "/opt",
        "/usr/local",
        "/var/log"
    ]
    
    for sys_dir in system_dirs:
        try:
            print(f"\n📁 Checking {sys_dir}...")
            sys_output = os.path.join(output_dir, sys_dir[1:])  # Remove leading /
            extract_directory_recursive(fs, sys_dir, sys_output, max_depth=2)
        except Exception as e:
            print(f"⚠️  Could not extract {sys_dir}: {e}")
    
    return True

if __name__ == "__main__":
    img_path = "/Users/andrew1/Desktop/raspberrypi_backup.img"
    output_dir = "/Users/andrew1/Documents/GitHub/GERTIE"
    
    print("Starting comprehensive file extraction from Raspberry Pi image...")
    success = extract_user_files(img_path, output_dir)
    
    if success:
        print("\nFile extraction completed!")
    else:
        print("\nFile extraction failed!")
