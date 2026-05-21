import struct
import sys
sys.path.insert(0, ".")

from osc import parse_osc

def make_osc_packet(address, tags="", args=[]):
    packet = address.encode('utf-8')
    pad_len = 4 - (len(packet) % 4)
    if pad_len == 0:
        pad_len = 4
    packet += b'\x00' * pad_len
    
    if tags:
        tag_str = "," + tags
        tag_bytes = tag_str.encode('utf-8')
        t_pad = 4 - (len(tag_bytes) % 4)
        if t_pad == 0:
            t_pad = 4
        tag_bytes += b'\x00' * t_pad
        packet += tag_bytes
        
        for tag, arg in zip(tags, args):
            if tag == 'f':
                packet += struct.pack('>f', arg)
            elif tag == 'i':
                packet += struct.pack('>i', arg)
            elif tag == 's':
                s_bytes = arg.encode('utf-8')
                s_pad = 4 - (len(s_bytes) % 4)
                if s_pad == 0:
                    s_pad = 4
                s_bytes += b'\x00' * s_pad
                packet += s_bytes
    return packet

def run_tests():
    print("Running OSC Parser Unit Tests in project directory...")
    
    p1 = make_osc_packet("/fan/on")
    addr1, args1 = parse_osc(p1)
    print("Test 1 parsed:", addr1, args1)
    assert addr1 == "/fan/on"
    assert args1 == []
    
    p2 = make_osc_packet("/fan/speed", "f", [0.75])
    addr2, args2 = parse_osc(p2)
    print("Test 2 parsed:", addr2, args2)
    assert addr2 == "/fan/speed"
    assert len(args2) == 1
    assert abs(args2[0] - 0.75) < 0.0001
    
    p3 = make_osc_packet("/mode/1", "i", [1])
    addr3, args3 = parse_osc(p3)
    print("Test 3 parsed:", addr3, args3)
    assert addr3 == "/mode/1"
    assert args3 == [1]
    
    p4 = make_osc_packet("/custom/event", "ifs", [42, 3.1415, "hello"])
    addr4, args4 = parse_osc(p4)
    print("Test 4 parsed:", addr4, args4)
    assert addr4 == "/custom/event"
    assert args4[0] == 42
    assert abs(args4[1] - 3.1415) < 0.0001
    assert args4[2] == "hello"
    
    print("\n[SUCCESS] All OSC parser tests passed successfully!")

if __name__ == "__main__":
    run_tests()
