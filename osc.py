# osc.py -- A lightweight, robust OSC (Open Sound Control) packet parser for MicroPython
import struct

def parse_osc(data):
    """
    Parses a binary OSC packet.
    Returns:
        (address_string, list_of_arguments) or (None, []) if parsing fails.
    """
    if not data or len(data) < 4:
        return None, []
        
    # OSC Address is a null-terminated string, padded with nulls to a multiple of 4 bytes
    null_idx = data.find(b'\x00')
    if null_idx == -1:
        return None, []
        
    try:
        address = data[:null_idx].decode('utf-8')
    except Exception:
        return None, []
        
    # Find start of type tag string (starts with ',' and padded to a multiple of 4)
    tag_start = ((null_idx // 4) + 1) * 4
    if tag_start >= len(data):
        # Packet has only address and no arguments
        return address, []
        
    if data[tag_start] != ord(','):
        # OSC packets without arguments might not have a type tag or it might be malformed.
        # But standard OSC 1.0 requires a comma prefix for arguments.
        # If it doesn't start with a comma, we just return the address.
        return address, []
        
    # Find the null terminator of the type tag string
    tag_null = data.find(b'\x00', tag_start)
    if tag_null == -1:
        return address, []
        
    try:
        tags = data[tag_start + 1 : tag_null].decode('utf-8')
    except Exception:
        return address, []
        
    # Arguments start after the padded type tag string
    arg_start = ((tag_null // 4) + 1) * 4
    
    args = []
    idx = arg_start
    
    for tag in tags:
        if idx >= len(data):
            break
            
        if tag == 'f':
            # Float (4-byte big-endian)
            if idx + 4 > len(data):
                break
            val = struct.unpack('>f', data[idx : idx + 4])[0]
            args.append(val)
            idx += 4
            
        elif tag == 'i':
            # Integer (4-byte big-endian signed)
            if idx + 4 > len(data):
                break
            val = struct.unpack('>i', data[idx : idx + 4])[0]
            args.append(val)
            idx += 4
            
        elif tag == 's':
            # String (null-terminated, padded to multiple of 4)
            s_null = data.find(b'\x00', idx)
            if s_null == -1:
                break
            try:
                val = data[idx:s_null].decode('utf-8')
                args.append(val)
            except Exception:
                break
            idx = ((s_null // 4) + 1) * 4
            
        # Add support for other simple OSC types if needed (e.g. True/False are tag-only)
        elif tag == 'T':  # True
            args.append(True)
        elif tag == 'F':  # False
            args.append(False)
        elif tag == 'N':  # Null
            args.append(None)
            
    return address, args
