"""Same advisory locking interface on Unix and native Windows, released on close."""
import errno
import os
import time

LOCK_EX, LOCK_NB, LOCK_UN = 2, 4, 8
if os.name != 'nt':
    from fcntl import flock, LOCK_EX, LOCK_NB, LOCK_UN
else:
    import msvcrt
    def flock(handle, operation):
        fd = handle if isinstance(handle, int) else handle.fileno()
        position = os.lseek(fd, 0, os.SEEK_CUR)
        if os.fstat(fd).st_size == 0:
            os.write(fd, b'\0')
        try:
            while True:
                os.lseek(fd, 0, os.SEEK_SET)
                try:
                    mode = msvcrt.LK_UNLCK if operation & LOCK_UN else msvcrt.LK_NBLCK
                    msvcrt.locking(fd, mode, 1)
                    return
                except OSError as error:
                    if error.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                        raise
                    if operation & (LOCK_NB | LOCK_UN):
                        raise BlockingIOError(errno.EAGAIN, 'Another editor owns this operation.') from error
                    time.sleep(.05)
        finally:
            os.lseek(fd, position, os.SEEK_SET)
