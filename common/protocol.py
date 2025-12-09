import json
import struct

CMD_UPLOAD = "upload"
CMD_DOWNLOAD = "download"
CMD_LIST = "list"
CMD_MESSAGE = "message"
CMD_BROADCAST = "broadcast"
CMD_JOIN = "join"
CMD_LEAVE = "leave"
CMD_NOTIFICATION = "notification"

STATUS_SUCCESS = "success"
STATUS_ERROR = "error"
STATUS_READY = "ready"

MSG_PRIVATE = "private"
MSG_BROADCAST = "broadcast"
MSG_NOTIFICATION = "notification"

HEADER_SIZE = 4
CHUNK_SIZE = 4096
MAX_MESSAGE_SIZE = 10 * 1024 * 1024


def encode_message(message_dict):
    json_str = json.dumps(message_dict)
    json_bytes = json_str.encode('utf-8')
    message_length = len(json_bytes)
    
    header = struct.pack('!I', message_length)
    
    return header + json_bytes


def decode_message(sock):
    raw_header = receive_exact(sock, HEADER_SIZE)
    if not raw_header:
        return None
    
    message_length = struct.unpack('!I', raw_header)[0]
    
    if message_length > MAX_MESSAGE_SIZE:
        raise ValueError(f"Message too large: {message_length} bytes")
    
    raw_message = receive_exact(sock, message_length)
    if not raw_message:
        return None
    
    json_str = raw_message.decode('utf-8')
    message_dict = json.loads(json_str)
    
    return message_dict


def receive_exact(sock, num_bytes):
    data = b''
    while len(data) < num_bytes:
        packet = sock.recv(num_bytes - len(data))
        if not packet:
            return None
        data += packet
    return data


def create_response(status, message="", data=None):
    response = {
        "status": status,
        "message": message
    }
    if data is not None:
        response["data"] = data
    return response


def create_file_upload_request(filename, filesize):
    return {
        "command": CMD_UPLOAD,
        "filename": filename,
        "size": filesize
    }


def create_file_download_request(filename):
    return {
        "command": CMD_DOWNLOAD,
        "filename": filename
    }


def create_list_request():
    return {
        "command": CMD_LIST
    }


def create_message_request(recipient, content, sender=""):
    return {
        "command": CMD_MESSAGE,
        "recipient": recipient,
        "content": content,
        "sender": sender
    }


def create_broadcast_request(content, sender=""):
    return {
        "command": CMD_BROADCAST,
        "content": content,
        "sender": sender
    }


def create_notification(notification_type, content):
    return {
        "type": MSG_NOTIFICATION,
        "notification_type": notification_type,
        "content": content
    }

