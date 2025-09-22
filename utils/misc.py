import os
from pathlib import Path


def to_absolute_path(path: str) -> str:
    p = Path(path)
    if not p.exists():
        raise argparse.ArgumentTypeError('path {} does not exist'.format(p))
    return str(p.resolve())

def to_absolute_path_create_if_not_existed(path: str) -> str:
    p = Path(path)
    if not p.exists():
        os.mkdir(p)
    return str(p.resolve())

def to_uint(num: str) -> int:
    try:
        int_num = int(num)
    except Exception as err:
        raise argparse.ArgumentTypeError(
            'Failed to parse max retries: {}'.format(err))
    if int_num < 0:
        raise argparse.ArgumentTypeError('max retries must not be negative')
    return int_num

