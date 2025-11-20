from PIL import Image
from PIL.ExifTags import TAGS
import os
import xml.etree.ElementTree as ET
from pymediainfo import MediaInfo

PNG_path = "4.PNG"
JPEG_path = "1.JPEG"
JPG_path= "2.JPG"
jpg_path= "3.jpg"
mp4_path= "5.mp4"
MOV_path= "6.MOV"
target_dir="photos"

def parse_xml_to_dict(xml_string):
    """
    Parse an XML string into nested Python dicts using ElementTree.
    Returns a dict with the root tag as the top-level key.
    """
    root = ET.fromstring(xml_string)
        
    return {root.tag: recursive_element_to_dict(root)}
        

def recursive_element_to_dict(element):
    """
    Recursively convert an ElementTree Element into a dict:
    - attributes become dict entries
    - child elements become nested dicts (or lists if tags repeat)
    - text content stored under '_text' when present
    """
    data = dict(element.attrib)

    children = list(element)
    if children:
        for child in children:
            child_tag = child.tag

            child_data = recursive_element_to_dict(child)

            if child_tag in data:
                if isinstance(data[child_tag], list):
                    data[child_tag].append(child_data)
                else:
                    data[child_tag] = [data[child_tag], child_data]
            else:
                data[child_tag] = child_data

    text = element.text
    if text and text.strip():
        data['_text'] = text.strip()

    if not data and text and text.strip():
        # If there are no attributes/children, return text directly
        return text.strip()

    return data

def get_exif_data(jpg_path):
    """
    Read EXIF metadata from JPEG/JPG files using Pillow.
    Returns a dict mapping EXIF tag names to values.
    """
    img = Image.open(jpg_path)
    exif_data = img.getexif()
    decoded_data = {}
    for tag_id, value in exif_data.items():
        tag_name = TAGS.get(tag_id, tag_id)
        decoded_data[tag_name] = value
        
    return decoded_data

def get_datetime_from_jpg(path):
    """
    Extract datetime from EXIF 'DateTime' (format 'YYYY:MM:DD HH:MM:SS').
    Returns a tuple: (year, month, day, hour, minute, second).
    """
    exif = get_exif_data(path)
    date,time=exif["DateTime"].split(" ")
    year,month,day=date.split(":")
    hour,minute,second=time.split(":")
    return (year,month,day,hour,minute,second)

def get_datetime_from_png(path):
    """
    Extract datetime from PNG XMP metadata.
    The code expects the XMP field 'DateCreated' under Adobe namespaces.
    Returns a tuple: (year, month, day, hour, minute, second).
    """
    img=Image.open(path)

    # XMP stored under 'XML:com.adobe.xmp' in Pillow's info dict
    result_xml = img.info["XML:com.adobe.xmp"]
    result_dict = parse_xml_to_dict(result_xml)

    result=result_dict["{adobe:ns:meta/}xmpmeta"]["{http://www.w3.org/1999/02/22-rdf-syntax-ns#}RDF"]["{http://www.w3.org/1999/02/22-rdf-syntax-ns#}Description"]["{http://ns.adobe.com/photoshop/1.0/}DateCreated"]["_text"]

    date,time=result.split("T")
    year,month,day=date.split("-")
    hour,minute,second=time.split(":")
    return (year,month,day,hour,minute,second)

def get_datetime_from_video(path):
    """
    Extract datetime from video metadata using pymediainfo.
    Looks up 'encoded_date' in MediaInfo JSON output.
    Returns a tuple: (year, month, day, hour, minute, second).
    """
    media_info = MediaInfo.parse(path).to_json()

    # crude/quick string search for "encoded_date"; MediaInfo JSON format can vary
    edate_start=media_info.find('"encoded_date": "')+17
    date,time=media_info[edate_start:edate_start+19].split(" ")
    year,month,day=date.split("-")
    hour,minute,second=time.split(":")
    return (year,month,day,hour,minute,second)

def get_datetime(path):
    """
    Dispatch based on file extension to the appropriate extractor.
    """
    ext=os.path.splitext(path)[1].lower()
    if ext in [".jpeg",".jpg"]:
        return get_datetime_from_jpg(path)
    elif ext==".png":
        return get_datetime_from_png(path)
    elif ext in [".mp4",".mov"]:
        return get_datetime_from_video(path)
    else:
        raise ValueError("Unsupported file format")
    
def change_filename_to_datetime(path,dir):
    """
    Rename the given file to a timestamp-based filename and move it into 'dir'.
    If a file with the same name exists in the target dir, append a counter.
    Returns the new path.
    """
    year,month,day,hour,minute,second=get_datetime(path)
    ext=os.path.splitext(path)[1].lower()
    new_filename=f"{year}-{month}-{day}_{hour}-{minute}-{second}{ext}"
    if os.path.exists(os.path.join(dir,new_filename)):
        counter=1
        while True:
            new_filename=f"{year}-{month}-{day}_{hour}-{minute}-{second}({counter}){ext}"
            if not os.path.exists(os.path.join(dir,new_filename)):
                break
            counter+=1
    new_path=os.path.join(dir,new_filename)
    # Move/rename file into target directory
    os.rename(path,new_path)
    return new_path

# Process all files in the 'base' directory and move them into target_dir
base_dir=os.listdir("base")
for file in base_dir:
    full_path=os.path.join("base",file)
    try:
        new_path=change_filename_to_datetime(full_path,target_dir)
        print(f"Renamed: {full_path} -> {new_path}")
    except Exception as e:
        # Report errors per file (missing metadata, unsupported formats, etc.)
        print(f"Error processing {full_path}: {e}")