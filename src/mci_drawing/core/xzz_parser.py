#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""XZZPCB V1.0 board-file parser (OpenBoardView-compatible).

Usage:
    python pcb_parser_proto.py <arquivo.pcb>
    python pcb_parser_proto.py <arquivo.pcb> --json saida.json

No external dependencies. Python 3.8+.
"""

import argparse
import functools
import json
import math
import struct
import sys
from pathlib import Path

MAGIC = b"XZZPCB"
MARKER = b"v6v6555v6v6"
DES_KEY = 0xDCFC12AC00000000
GLOBAL_SCALE = 10000
HEADER_SIZE = 0x20

# ---------------------------------------------------------------------------
# DES (FIPS 46-3), identical to OpenBoardView src/openboardview/Crypto/des.c
# ---------------------------------------------------------------------------

_IP = (
    58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6, 64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1, 59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5, 63, 55, 47, 39, 31, 23, 15, 7,
)
_FP = (
    40, 8, 48, 16, 56, 24, 64, 32, 39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30, 37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28, 35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26, 33, 1, 41, 9, 49, 17, 57, 25,
)
_E = (
    32, 1, 2, 3, 4, 5, 4, 5, 6, 7, 8, 9, 8, 9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17, 16, 17, 18, 19, 20, 21, 20, 21, 22, 23,
    24, 25, 24, 25, 26, 27, 28, 29, 28, 29, 30, 31, 32, 1,
)
_P = (
    16, 7, 20, 21, 29, 12, 28, 17, 1, 15, 23, 26, 5, 18, 31, 10,
    2, 8, 24, 14, 32, 27, 3, 9, 19, 13, 30, 6, 22, 11, 4, 25,
)
_PC1 = (
    57, 49, 41, 33, 25, 17, 9, 1, 58, 50, 42, 34, 26, 18, 10, 2,
    59, 51, 43, 35, 27, 19, 11, 3, 60, 52, 44, 36, 63, 55, 47, 39,
    31, 23, 15, 7, 62, 54, 46, 38, 30, 22, 14, 6, 61, 53, 45, 37,
    29, 21, 13, 5, 28, 20, 12, 4,
)
_PC2 = (
    14, 17, 11, 24, 1, 5, 3, 28, 15, 6, 21, 10, 23, 19, 12, 4,
    26, 8, 16, 7, 27, 20, 13, 2, 41, 52, 31, 37, 47, 55, 30, 40,
    51, 45, 33, 48, 44, 49, 39, 56, 34, 53, 46, 42, 50, 36, 29, 32,
)
_SHIFTS = (1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1)
_SBOX = (
    (14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7,
     0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8,
     4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0,
     15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13),
    (15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10,
     3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5,
     0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15,
     13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9),
    (10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8,
     13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1,
     13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7,
     1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12),
    (7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15,
     13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9,
     10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4,
     3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14),
    (2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9,
     14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6,
     4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14,
     11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3),
    (12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11,
     10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8,
     9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6,
     4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13),
    (4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1,
     13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6,
     1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2,
     6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12),
    (13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7,
     1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2,
     7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8,
     2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11),
)


def _permute(value, table, in_bits):
    out = 0
    for pos in table:
        out = (out << 1) | ((value >> (in_bits - pos)) & 1)
    return out


def _subkeys(key):
    pc1 = _permute(key, _PC1, 64)
    c, d = pc1 >> 28, pc1 & 0x0FFFFFFF
    result = []
    for shift in _SHIFTS:
        c = ((c << shift) | (c >> (28 - shift))) & 0x0FFFFFFF
        d = ((d << shift) | (d >> (28 - shift))) & 0x0FFFFFFF
        result.append(_permute((c << 28) | d, _PC2, 56))
    return tuple(result)


_SUBKEYS = _subkeys(DES_KEY)
_SUBKEYS_DEC = tuple(reversed(_SUBKEYS))


@functools.lru_cache(maxsize=1 << 20)
def _des_block(chunk):
    """Decrypt one DES block stored big-endian (OpenBoardView convention)."""
    value = int.from_bytes(chunk, "big")
    ip = _permute(value, _IP, 64)
    left, right = ip >> 32, ip & 0xFFFFFFFF
    for key in _SUBKEYS_DEC:
        expanded = _permute(right, _E, 32) ^ key
        substituted = 0
        for j in range(8):
            six = (expanded >> (42 - 6 * j)) & 0x3F
            row = ((six >> 4) & 2) | (six & 1)
            col = (six >> 1) & 15
            substituted = (substituted << 4) | _SBOX[j][(row << 4) | col]
        left, right = right, left ^ _permute(substituted, _P, 32)
    return _permute((right << 32) | left, _FP, 64).to_bytes(8, "big")


def des_decrypt(data):
    """ECB decryption with the XZZ key; trailing partial block is zeroed."""
    out = bytearray(len(data))
    for i in range(0, len(data) - 7, 8):
        out[i:i + 8] = _des_block(data[i:i + 8])
    return bytes(out)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

class XZZParseError(Exception):
    pass


def u32(buf, offset, what="u32"):
    if offset < 0 or offset + 4 > len(buf):
        raise XZZParseError("offset 0x%X fora do arquivo ao ler %s" % (offset, what))
    return struct.unpack_from("<I", buf, offset)[0]


def u8(buf, offset, what="u8"):
    if offset < 0 or offset >= len(buf):
        raise XZZParseError("offset 0x%X fora do arquivo ao ler %s" % (offset, what))
    return buf[offset]


def text(raw):
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("latin-1", errors="replace")


def arc_segments(start_angle, end_angle, radius, center):
    """Same 10-point approximation used by OpenBoardView."""
    start_angle, end_angle = int(start_angle), int(end_angle)
    if start_angle > end_angle:
        start_angle, end_angle = end_angle, start_angle
    if end_angle - start_angle > 180:
        start_angle += 360
    start = math.radians(start_angle)
    end = math.radians(end_angle)
    step = (end - start) / 9.0
    cx, cy = center

    def point(angle):
        return [int(cx + radius * math.cos(angle)), int(cy + radius * math.sin(angle))]

    previous = point(start)
    segments = []
    for i in range(1, 10):
        current = point(start + i * step)
        segments.append([previous, current])
        previous = current
    return segments


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

class XZZBoard:
    def __init__(self, path, keep_artifacts=True):
        self.path = Path(path)
        self.keep_artifacts = keep_artifacts
        self.raw = self.path.read_bytes()
        self.data = self.raw
        self.xor_key = 0
        self.header = {}
        self.block_counts = {}
        self.nets = []
        self.net_by_index = {}
        self.components = []
        self.pads = []
        self.layers = {}
        self.outline_segments = []
        self.outline_arcs = []
        self.artifacts = []
        self.metadata = {}
        self.translation = {"x": 0, "y": 0}
        self.warnings = []
        self._parse()

    # -- header / obfuscation -------------------------------------------------
    def _deobfuscate(self):
        data = self.raw
        if data[:6] != MAGIC:
            if len(data) <= 0x10 or data[0x10] == 0:
                raise XZZParseError("magic XZZPCB ausente")
            xor_key = data[0x10]
            probe = bytes(b ^ xor_key for b in data[:6])
            if probe != MAGIC:
                raise XZZParseError("magic XZZPCB ausente após XOR")
            marker = data.find(MARKER)
            limit = len(data) if marker < 0 else marker
            data = bytearray(data)
            for i in range(limit):
                data[i] ^= xor_key
            data = bytes(data)
            self.xor_key = xor_key
        self.data = data

    def _add_artifact(self, record):
        if self.keep_artifacts:
            self.artifacts.append(record)

    def _layer(self, index):
        layer = self.layers.setdefault(index, {
            "index": index,
            "arcs": 0,
            "vias": 0,
            "lines": 0,
            "texts": 0,
            "parts": 0,
            "test_pads": 0,
            "polygons": 0,
        })
        return layer

    # -- sections -------------------------------------------------------------
    def _parse_net_block(self, start, size):
        if size < 8:
            return
        end = min(start + size, len(self.data))
        pos = start
        while pos + 8 <= end:
            net_size = u32(self.data, pos, "net_size")
            if net_size < 8 or pos + net_size > end:
                self.warnings.append("net block inválido em 0x%X (size=%d)" % (pos, net_size))
                break
            net_index = u32(self.data, pos + 4, "net_index")
            name = text(self.data[pos + 8:pos + net_size])
            entry = {"index": net_index, "name": name, "offset": pos}
            self.nets.append(entry)
            self.net_by_index[net_index] = name
            pos += net_size

    def _parse_arc(self, block, offset):
        if len(block) < 28:
            raise XZZParseError("bloco ARC curto")
        layer, x, y, radius, angle_start, angle_end, width = struct.unpack_from("<7I", block, 0)
        unknown = u32(block, 28, "arc_unknown") if len(block) >= 32 else 0
        self._layer(layer)["arcs"] += 1
        cx, cy = x // GLOBAL_SCALE, y // GLOBAL_SCALE
        rec = {
            "layer_index": layer,
            "center": [cx, cy],
            "radius": radius // GLOBAL_SCALE,
            "start_angle": angle_start // GLOBAL_SCALE,
            "end_angle": angle_end // GLOBAL_SCALE,
            "stroke_width": width,
            "unknown": unknown,
            "offset": offset,
        }
        self._add_artifact({"kind": "arc", **rec})
        if layer == 28:
            self.outline_arcs.append(rec)
            self.outline_segments.extend(
                arc_segments(rec["start_angle"], rec["end_angle"], rec["radius"], (cx, cy))
            )

    def _parse_line(self, block, offset):
        if len(block) < 24:
            raise XZZParseError("bloco LINE curto")
        layer, x1, y1, x2, y2, width = struct.unpack_from("<6I", block, 0)
        net_index = u32(block, 24, "line_net_index") if len(block) >= 28 else 0
        self._layer(layer)["lines"] += 1
        seg = [
            [x1 // GLOBAL_SCALE, y1 // GLOBAL_SCALE],
            [x2 // GLOBAL_SCALE, y2 // GLOBAL_SCALE],
        ]
        rec = {
            "layer_index": layer,
            "points": seg,
            "stroke_width": width,
            "net_index": net_index,
            "net": self.net_by_index.get(net_index),
            "offset": offset,
        }
        self._add_artifact({"kind": "line", **rec})
        if layer == 28:
            self.outline_segments.append(seg)

    @staticmethod
    def _decode_text_payload(payload):
        """TEXT body: layer, x, y, width, height, u32 zero, u16 marker, u32 len, bytes."""
        if len(payload) < 30:
            return {"strings": [], "truncated": True}
        layer, x, y, width, height, reserved = struct.unpack_from("<6I", payload, 0)
        marker = struct.unpack_from("<H", payload, 24)[0]
        length = u32(payload, 26, "text_length")
        raw = payload[30:30 + length]
        return {
            "layer_index": layer,
            "position": [x // GLOBAL_SCALE, y // GLOBAL_SCALE],
            "position_raw": [x, y],
            "width": width,
            "height": height,
            "reserved": reserved,
            "marker": marker,
            "string": text(raw),
            "strings": [text(raw)] if raw else [],
            "truncated": len(payload) < 30 + length,
        }

    def _parse_text(self, block, offset):
        decoded = self._decode_text_payload(block)
        self._layer(decoded.get("layer_index", 0))["texts"] += 1
        self._add_artifact({"kind": "text", "offset": offset, **decoded})

    def _parse_via(self, block, offset):
        if len(block) < 32:
            return
        x, y, outer, inner, first_layer, last_layer, net_index, unknown = struct.unpack_from("<8I", block, 0)
        self._layer(first_layer)["vias"] += 1
        self._add_artifact({
            "kind": "via",
            "position": [x // GLOBAL_SCALE, y // GLOBAL_SCALE],
            "position_raw": [x, y],
            "outer_diameter": outer,
            "inner_diameter": inner,
            "first_layer": first_layer,
            "last_layer": last_layer,
            "net_index": net_index,
            "net": self.net_by_index.get(net_index),
            "unknown": unknown,
            "trailing": block[32:].hex(),
            "offset": offset,
        })

    def _parse_polygon(self, block, offset):
        if len(block) < 36:
            return
        values = struct.unpack_from("<9I", block, 0)
        self._layer(values[0])["polygons"] = self._layer(values[0]).get("polygons", 0) + 1
        points = [[values[i] // GLOBAL_SCALE, values[i + 1] // GLOBAL_SCALE]
                  for i in range(1, 9, 2)]
        self._add_artifact({
            "kind": "polygon",
            "layer_index": values[0],
            "points": points,
            "raw_values": list(values),
            "offset": offset,
        })

    # -- encrypted PART block -------------------------------------------------
    def _parse_pin(self, block, pos, part_index, part_name):
        size = u32(block, pos, "pin_size")
        end = pos + size + 4
        if end > len(block):
            raise XZZParseError("pin block estoura bloco de parte")
        cursor = pos + 4
        pin_unknown = u32(block, cursor, "pin_unknown")       # offset +4
        cursor += 4
        x_raw = u32(block, cursor, "pin_x")
        cursor += 4
        y_raw = u32(block, cursor, "pin_y")
        cursor += 4
        pin_extra = struct.unpack_from("<2I", block, cursor)  # +8 bytes
        cursor += 8
        name_size = u32(block, cursor, "pin_name_size")
        cursor += 4
        if cursor + name_size > end:
            raise XZZParseError("nome de pin estoura bloco")
        pin_name = text(block[cursor:cursor + name_size])
        cursor += name_size
        pin_tail = block[cursor:cursor + 32]                   # 32 bytes não decodificados
        cursor += 32
        net_index = u32(block, cursor, "pin_net_index") if cursor + 4 <= end else 0
        net_name = self.net_by_index.get(net_index)
        if net_name in ("NC", "UNCONNECTED"):
            net_name = "UNCONNECTED"
        pad = {
            "component_index": part_index,
            "component": part_name,
            "number": pin_name,
            "name": pin_name,
            "x_raw": x_raw,
            "y_raw": y_raw,
            "x": x_raw // GLOBAL_SCALE,
            "y": y_raw // GLOBAL_SCALE,
            "net_index": net_index,
            "net": net_name,
            "layer": 17,
            "side": "top",
            "unknown": pin_unknown,
            "extra_fields": list(pin_extra),
            "tail32": pin_tail.hex(),
            "size": size,
            "part_offset": pos,
        }
        self.pads.append(pad)
        return end

    def _parse_part(self, block, offset):
        plain = des_decrypt(block)
        if len(plain) < 26:
            raise XZZParseError("bloco PART curto após DES")
        part_size = u32(plain, 0, "part_size")
        reserved18 = plain[4:22]
        group_size = u32(plain, 22, "part_group_size")
        cursor = 26
        group_name = ""
        if group_size:
            if cursor + group_size > len(plain):
                raise XZZParseError("group name estoura bloco")
            group_name = text(plain[cursor:cursor + group_size])
            cursor += group_size
        if u8(plain, cursor, "part_marker") != 0x06:
            raise XZZParseError("marcador 0x06 ausente em PART")
        label_block = plain[cursor:]
        cursor += 31
        name_size = u32(plain, cursor, "part_name_size")
        cursor += 4
        if cursor + name_size > len(plain):
            raise XZZParseError("nome de parte estoura bloco")
        part_name = text(plain[cursor:cursor + name_size])
        cursor += name_size

        part_index = len(self.components) + 1
        first_pad = len(self.pads)
        subblocks = []
        limit = min(part_size + 4, len(plain))
        while cursor < limit:
            sub_type = u8(plain, cursor, "part_subtype")
            cursor += 1
            if sub_type == 0:
                break
            if sub_type in (0x01, 0x05, 0x06):
                sub_size = u32(plain, cursor, "part_sub_size")
                start = cursor + 4
                if start + sub_size > len(plain):
                    self.warnings.append("sub-bloco 0x%02X truncado em %s" % (sub_type, part_name))
                    break
                payload = plain[start:start + sub_size]
                if sub_type == 0x06:
                    decoded = self._decode_text_payload(payload)
                    subblocks.append({
                        "type": sub_type,
                        "size": sub_size,
                        "strings": decoded["strings"],
                        "label": decoded["string"],
                        "layer_index": decoded["layer_index"],
                        "payload_hex": payload[:48].hex(),
                    })
                    self._layer(decoded["layer_index"])["texts"] += 1
                else:
                    subblocks.append({
                        "type": sub_type,
                        "size": sub_size,
                        "strings": [],
                        "payload_hex": payload[:48].hex(),
                    })
                cursor = start + sub_size
            elif sub_type == 0x09:
                pin_size = u32(plain, cursor, "pin_size")
                cursor = self._parse_pin(plain, cursor, part_index, part_name)
                subblocks.append({"type": 0x09, "size": pin_size})
            else:
                self.warnings.append("sub-bloco desconhecido 0x%02X em %s (0x%X)" % (sub_type, part_name, offset))
                break

        component = {
            "index": part_index,
            "name": part_name,
            "group": group_name,
            "reserved18": reserved18.hex(),
            "label_block": label_block[:48].hex(),
            "first_pad": first_pad + 1,
            "last_pad": len(self.pads),
            "pad_count": len(self.pads) - first_pad,
            "subblocks": [s for s in subblocks if s.get("type") != 0x09],
            "size": part_size,
            "offset": offset,
        }
        self.components.append(component)
        self._layer(17)["parts"] += 1

    # -- unencrypted TEST PAD block ------------------------------------------
    def _parse_test_pad(self, block, offset):
        if len(block) < 24:
            raise XZZParseError("bloco TEST PAD curto")
        pad_number = u32(block, 0, "test_pad_number")
        x_raw = u32(block, 4, "test_pad_x")
        y_raw = u32(block, 8, "test_pad_y")
        inner_diameter = u32(block, 12, "test_pad_inner_diameter")
        unknown = u32(block, 16, "test_pad_unknown")
        name_size = u32(block, 20, "test_pad_name_size")
        if 24 + name_size > len(block):
            raise XZZParseError("nome de test pad estoura bloco")
        name = text(block[24:24 + name_size])
        net_index = u32(block, len(block) - 4, "test_pad_net_index")
        net_name = self.net_by_index.get(net_index, "")
        if net_name in ("NC", "UNCONNECTED"):
            net_name = ""
        part_index = len(self.components) + 1
        part_name = "..." + name
        self.pads.append({
            "component_index": part_index,
            "component": part_name,
            "number": name,
            "name": name,
            "x_raw": x_raw,
            "y_raw": y_raw,
            "x": x_raw // GLOBAL_SCALE,
            "y": y_raw // GLOBAL_SCALE,
            "net_index": net_index,
            "net": net_name,
            "layer": 17,
            "side": "top",
            "kind": "test_pad",
            "pad_number": pad_number,
            "inner_diameter": inner_diameter,
            "unknown": unknown,
            "offset": offset,
        })
        self.components.append({
            "index": part_index,
            "name": part_name,
            "group": "",
            "kind": "test_pad",
            "first_pad": len(self.pads),
            "last_pad": len(self.pads),
            "pad_count": 1,
            "subblocks": [],
            "size": len(block) - 5,
            "offset": offset,
        })
        self._layer(17)["test_pads"] += 1

    def _parse_trailer(self, offset):
        pos = self.data.find(MARKER, offset)
        if pos < 0:
            return
        tail = self.data[pos + len(MARKER):]
        decoded = text(tail)
        lines = [line for line in decoded.splitlines() if line]
        ol_pairs = []
        for line in lines:
            if line.startswith("=OL="):
                body = line[4:]
                if "(" in body and body.endswith(")"):
                    left, right = body[:-1].split("(", 1)
                    ol_pairs.append([left, right])
        json_obj = None
        json_start = tail.find(b"{")
        if json_start >= 0:
            try:
                json_obj = json.loads(tail[json_start:].decode("utf-8", errors="replace"))
            except (ValueError, UnicodeDecodeError):
                pass
        self.metadata = {
            "marker_offset": pos,
            "lines": lines[:20],
            "line_count": len(lines),
            "ol_pairs": ol_pairs,
            "ol_count": len(ol_pairs),
            "json": json_obj,
        }

    # -- top level ------------------------------------------------------------
    def _parse(self):
        self._deobfuscate()
        data = self.data
        main_offset = u32(data, 0x20, "main_data_offset")
        net_offset = u32(data, 0x28, "net_data_offset")
        main_start = main_offset + HEADER_SIZE
        net_start = net_offset + HEADER_SIZE
        main_size = u32(data, main_start, "main_data_blocks_size")
        net_size = u32(data, net_start, "net_block_size")
        total_end = net_start + 4 + net_size
        if total_end > len(data):
            raise XZZParseError("net block estoura o arquivo (0x%X > 0x%X)" % (total_end, len(data)))
        self.header = {
            "magic": text(data[:6]),
            "xor_key": self.xor_key,
            "main_data_offset": main_offset,
            "net_data_offset": net_offset,
            "main_data_start": main_start,
            "net_data_start": net_start,
            "main_data_blocks_size": main_size,
            "net_block_size": net_size,
        }
        self._parse_net_block(net_start + 4, net_size)
        self._parse_trailer(net_start + 4 + net_size)

        cursor = main_start + 4
        end = cursor + main_size
        if end > len(data):
            raise XZZParseError("main block estoura o arquivo")
        while cursor < end:
            block_type = u8(data, cursor, "block_type")
            block_size = u32(data, cursor + 1, "block_size")
            body_start = cursor + 5
            if body_start + block_size > len(data):
                raise XZZParseError("bloco 0x%02X em 0x%X estoura o arquivo" % (block_type, cursor))
            block = data[body_start:body_start + block_size]
            self.block_counts[block_type] = self.block_counts.get(block_type, 0) + 1
            if block_type == 0x01:
                self._parse_arc(block, cursor)
            elif block_type == 0x05:
                self._parse_line(block, cursor)
            elif block_type == 0x07:
                self._parse_part(block, cursor)
            elif block_type == 0x09:
                self._parse_test_pad(block, cursor)
            elif block_type == 0x02:
                self._parse_via(block, cursor)
            elif block_type == 0x03:
                self._parse_polygon(block, cursor)
            elif block_type == 0x06:
                self._parse_text(block, cursor)
            cursor = body_start + block_size

        if self.outline_segments:
            tx = min(min(p[0] for p in seg) for seg in self.outline_segments)
            ty = min(min(p[1] for p in seg) for seg in self.outline_segments)
            self.translation = {"x": tx, "y": ty}
            for segment in self.outline_segments:
                segment[0][0] -= tx
                segment[0][1] -= ty
                segment[1][0] -= tx
                segment[1][1] -= ty
            for pad in self.pads:
                pad["x"] -= tx
                pad["y"] -= ty

    # -- output ---------------------------------------------------------------
    def summary(self):
        lines = [
            "Arquivo: %s" % self.path.name,
            "Tamanho: %d bytes" % len(self.raw),
            "Magic: %s   XOR: 0x%02X" % (self.header.get("magic"), self.xor_key),
            "main_data: offset=0x%X start=0x%X size=0x%X" % (
                self.header["main_data_offset"], self.header["main_data_start"],
                self.header["main_data_blocks_size"]),
            "net_data:  offset=0x%X start=0x%X size=0x%X" % (
                self.header["net_data_offset"], self.header["net_data_start"],
                self.header["net_block_size"]),
            "Blocos: %s" % ", ".join("0x%02X=%d" % (k, v) for k, v in sorted(self.block_counts.items())),
            "Componentes: %d   Pads: %d   Nets: %d   Camadas: %d" % (
                len(self.components), len(self.pads), len(self.nets), len(self.layers)),
            "Translação da origem: x=%d y=%d (unidades de 1/10000 in)" % (
                self.translation["x"], self.translation["y"]),
            "Segmentos de contorno: %d   Arcos: %d" % (
                len(self.outline_segments), len(self.outline_arcs)),
            "Trailer: marker @%s  linhas=%d  =OL=%d  JSON=%s" % (
                ("0x%X" % self.metadata["marker_offset"]) if self.metadata else "-",
                self.metadata.get("line_count", 0), self.metadata.get("ol_count", 0),
                "sim" if self.metadata.get("json") else "nao"),
        ]
        if self.components:
            c = self.components[0]
            lines.append("Exemplo componente: #%d %r (grupo %r, %d pads)" % (
                c["index"], c["name"], c.get("group", ""), c["pad_count"]))
        if self.pads:
            p = self.pads[0]
            lines.append("Exemplo pad: %s.%s -> %r @ (%d, %d) net=%r idx=%d" % (
                p["component"], p["number"], p["name"], p["x"], p["y"],
                p["net"], p["net_index"]))
        if self.nets:
            n = self.nets[0]
            lines.append("Exemplo net: idx=%d %r" % (n["index"], n["name"]))
        if self.warnings:
            lines.append("Avisos: %d (primeiro: %s)" % (len(self.warnings), self.warnings[0]))
        return "\n".join(lines)

    def to_dict(self):
        layers = []
        for index in sorted(self.layers):
            info = dict(self.layers[index])
            info["name"] = LAYER_NAMES.get(index, "unknown")
            layers.append(info)
        return {
            "file": str(self.path),
            "size": len(self.raw),
            "magic": self.header.get("magic"),
            "xor_key": self.xor_key,
            "header": self.header,
            "counts": {
                "blocks": {"0x%02X" % k: v for k, v in sorted(self.block_counts.items())},
                "components": len(self.components),
                "pads": len(self.pads),
                "nets": len(self.nets),
                "layers": len(self.layers),
            },
            "translation": self.translation,
            "coordinate_scale": GLOBAL_SCALE,
            "layers": layers,
            "components": self.components,
            "pads": self.pads,
            "nets": self.nets,
            "outline_segments": self.outline_segments,
            "outline_arcs": self.outline_arcs,
            "metadata": self.metadata,
            "artifacts": self.artifacts,
            "warnings": self.warnings,
        }


LAYER_NAMES = {
    1: "trace-1", 2: "trace-2", 3: "trace-3", 4: "trace-4",
    5: "trace-5", 6: "trace-6", 7: "trace-7", 8: "trace-8",
    9: "trace-9", 10: "trace-10", 11: "trace-11", 12: "trace-12",
    13: "trace-13", 14: "trace-14", 15: "trace-15", 16: "trace-16",
    17: "silkscreen", 28: "board-edge",
}


def parse_file(path):
    return XZZBoard(path)


def parse_pcb(path):
    """Adapter used by the board app: returns plain dicts, no custom classes."""
    board = XZZBoard(path, keep_artifacts=True)
    nets = {}
    for entry in board.nets:
        nets.setdefault(entry["name"], []).append(entry["index"])
    for pad in board.pads:
        name = pad.get("net") or ""
        if name and name not in nets:
            nets[name] = []
        if name and pad["net_index"] not in nets.get(name, []):
            nets.setdefault(name, []).append(pad["net_index"])

    pad_rows = []
    for pad in board.pads:
        pad_rows.append({
            "x": pad["x"],
            "y": pad["y"],
            "layer": pad.get("layer", 17),
            "net": pad.get("net") or "",
            "component": pad["component"],
            "number": pad["number"],
            "net_index": pad["net_index"],
            "x_raw": pad["x_raw"],
            "y_raw": pad["y_raw"],
            "inner_diameter": pad.get("inner_diameter", 0),
            "kind": pad.get("kind", ""),
        })

    pads_by_component = {}
    for row in pad_rows:
        pads_by_component.setdefault(row["component"], []).append(row)
    components = []
    for comp in board.components:
        rows = pads_by_component.get(comp["name"], [])
        if rows:
            x = round(sum(r["x"] for r in rows) / len(rows))
            y = round(sum(r["y"] for r in rows) / len(rows))
            layer = rows[0]["layer"]
        else:
            x = y = 0
            layer = 17
        components.append({
            "ref": comp["name"],
            "x": x,
            "y": y,
            "layer": layer,
            "index": comp["index"],
            "group": comp.get("group", ""),
            "pad_count": comp["pad_count"],
        })

    tx, ty = board.translation["x"], board.translation["y"]
    geometry = {"lines": [], "arcs": [], "vias": [], "polygons": [], "texts": []}
    artifact_keys = {"line": "lines", "arc": "arcs", "via": "vias",
                     "polygon": "polygons", "text": "texts"}
    for item in board.artifacts:
        target = geometry.get(artifact_keys.get(item.get("kind")))
        if target is None:
            continue
        record = dict(item)
        if "points" in record:
            record["points"] = [[point[0] - tx, point[1] - ty]
                                for point in record["points"]]
        if "center" in record:
            record["center"] = [record["center"][0] - tx, record["center"][1] - ty]
        if "position" in record:
            record["position"] = [record["position"][0] - tx, record["position"][1] - ty]
        target.append(record)

    return {
        "geometry": geometry,
        "outline_segments": board.outline_segments,
        "pads": pad_rows,
        "components": components,
        "nets": nets,
        "layers": board.to_dict()["layers"],
        "metadata": {
            **board.metadata,
            "header": board.header,
            "counts": board.to_dict()["counts"],
            "translation": board.translation,
            "coordinate_scale": GLOBAL_SCALE,
            "warnings": board.warnings,
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Parser de arquivos de board view XZZPCB V1.0")
    parser.add_argument("pcb", help="arquivo .pcb")
    parser.add_argument("--json", dest="json_path", help="exporta dados estruturados em JSON")
    args = parser.parse_args(argv)
    try:
        board = parse_file(args.pcb)
    except (XZZParseError, OSError) as exc:
        print("ERRO: %s" % exc, file=sys.stderr)
        return 2
    print(board.summary())
    if args.json_path:
        out = Path(args.json_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(board.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        print("JSON: %s" % out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
