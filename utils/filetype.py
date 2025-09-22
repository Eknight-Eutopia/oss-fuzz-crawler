import filetype


MIME_MAGIC_DICT = {
    "image/astc": (b'\x13\xab\xa1\x5c', 0),
    "image/heic": (b'\x66\x74\x79\x70\x68\x65\x69\x63', 4),
    "image/heif": (b'\x66\x74\x79\x70\x68\x65\x69\x78', 4),
    "image/x-fuji-raf": (b'\x46\x55\x4a\x49\x46\x49\x4c\x4d\x43\x43\x44\x2d\x52\x41\x57', 0),
    "image/x-olympus-orf": (b'\x49\x49\x52\x4f', 0),
}

def get_filetype(filepath: str) -> str:
    """
    Get the MIME type of a file using the filetype library.
    """
    kind = filetype.guess(filepath)
    if kind is None:
        for magic_mime, magic_bytes in MIME_MAGIC_DICT.items():
            with open(filepath, 'rb') as f:
                tmp_bytes = f.read(len(magic_bytes[0]) + magic_bytes[1])
                # print(f"Checking magic bytes for {magic_mime}: {tmp_bytes}")
                if tmp_bytes[magic_bytes[1]: ] == magic_bytes[0]:
                    return magic_mime
        return 'unknown'
    return kind.mime
