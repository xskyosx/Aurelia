"""Reversible K2/013 framing and trit encoding."""
from __future__ import annotations
import binascii

TRIT_TO_SYMBOL = ("0", "1", "3")
SYMBOL_TO_TRIT = {symbol: value for value, symbol in enumerate(TRIT_TO_SYMBOL)}
MAGIC = b"K2"
VERSION = 1
HEADER_SIZE = 7
CHECKSUM_SIZE = 4

class K2CodecError(ValueError):
    """Invalid K2/013 data or frame."""

def _byte_to_trits(value: int) -> str:
    if not 0 <= value <= 255:
        raise K2CodecError("Byte value out of range.")
    digits = [0] * 6
    remaining = value
    for index in range(5, -1, -1):
        digits[index] = remaining % 3
        remaining //= 3
    return "".join(TRIT_TO_SYMBOL[digit] for digit in digits)

def _trits_to_byte(symbols: str) -> int:
    if len(symbols) != 6 or any(char not in SYMBOL_TO_TRIT for char in symbols):
        raise K2CodecError("Each encoded byte must contain exactly six symbols from 0, 1, 3.")
    value = 0
    for char in symbols:
        value = value * 3 + SYMBOL_TO_TRIT[char]
    if value > 255:
        raise K2CodecError("Encoded trit group exceeds byte range.")
    return value

def encode_bytes(data: bytes) -> str:
    """Encode arbitrary bytes into six-symbol 013 groups per byte."""
    if not isinstance(data, bytes):
        raise TypeError("data must be bytes")
    return "".join(_byte_to_trits(value) for value in data)

def decode_bytes(symbols: str) -> bytes:
    """Decode a raw 013 symbol stream created by encode_bytes."""
    if not isinstance(symbols, str) or not symbols or len(symbols) % 6:
        raise K2CodecError("Symbol stream must be non-empty and divisible into six-symbol groups.")
    return bytes(_trits_to_byte(symbols[index:index + 6]) for index in range(0, len(symbols), 6))

def encode_source(source: str, encoding: str = "utf-8") -> str:
    """Frame and encode source text. Exact bytes are preserved, not normalized."""
    if not isinstance(source, str):
        raise TypeError("source must be str")
    payload = source.encode(encoding)
    frame = MAGIC + bytes((VERSION,)) + len(payload).to_bytes(4, "big") + payload
    frame += (binascii.crc32(frame) & 0xFFFFFFFF).to_bytes(4, "big")
    return encode_bytes(frame)

def decode_source(symbols: str, encoding: str = "utf-8") -> str:
    """Validate and decode a complete framed source stream."""
    frame = decode_bytes(symbols)
    if len(frame) < HEADER_SIZE + CHECKSUM_SIZE:
        raise K2CodecError("Frame is too short.")
    if frame[:2] != MAGIC:
        raise K2CodecError("Invalid K2 frame magic.")
    if frame[2] != VERSION:
        raise K2CodecError("Unsupported K2 frame version.")
    payload_length = int.from_bytes(frame[3:7], "big")
    if len(frame) != HEADER_SIZE + payload_length + CHECKSUM_SIZE:
        raise K2CodecError("Frame length does not match declared payload length.")
    expected_crc = int.from_bytes(frame[-4:], "big")
    actual_crc = binascii.crc32(frame[:-4]) & 0xFFFFFFFF
    if actual_crc != expected_crc:
        raise K2CodecError("CRC32 mismatch: signal data is corrupted.")
    try:
        return frame[HEADER_SIZE:-CHECKSUM_SIZE].decode(encoding)
    except UnicodeDecodeError as exc:
        raise K2CodecError("Payload is not valid text for the selected encoding.") from exc
