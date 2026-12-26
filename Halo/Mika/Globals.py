from TSN_Abstracter import *;
import pickle, lzma, json;








# MikaRoll Header
VERSION: tuple[int, int, int] = (1,1,1);
ROLL_SIGNATURE: bytes = "MikaRoll".encode("ASCII");
ROLL_VERSION: bytes = b"".join([x.to_bytes(1, "little") for x in VERSION]);
ROLL_RESERVED: bytes = b"\xFF\xFF\xFF";



# Helper Functions / Classes
class NotFound(Exception): ...;