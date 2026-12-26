"""Extract UV triangles and material IDs from the NAM portal mesh at build time."""
from struct import Struct, unpack_from

VERTEX = Struct("<5f")


def blocks(data):
    if data[:4] != b"3DMD" or unpack_from("<I", data, 4)[0] != len(data):
        raise ValueError("Invalid S3D header")
    # Some exported NAM meshes declare a PRIM length longer than its data.
    # The single-frame meshes used here have these ordered section markers.
    offset = 8
    for name in (b"HEAD", b"VERT", b"INDX", b"PRIM", b"MATS", b"ANIM"):
        position = data.find(name, offset)
        if position < 0:
            raise ValueError(f"Missing S3D section {name}")
        size, = unpack_from("<I", data, position + 4)
        if size < 8 or position + size > len(data):
            raise ValueError(f"Invalid S3D section {name}")
        yield name, data[position + 8:position + size]
        offset = position + 8


def material_ids(section):
    count, = unpack_from("<I", section)
    offset = 4
    groups = []
    for _ in range(count):
        offset += 15
        texture_count = section[offset]
        offset += 1
        textures = []
        for _ in range(texture_count):
            iid, = unpack_from("<I", section, offset)
            textures.append(iid)
            offset += 13 + section[offset + 12]
        groups.append(textures)
    if offset != len(section):
        raise ValueError("Unexpected S3D v1.5 material table size")
    return groups


def portal_faces(data):
    sections = dict(blocks(data))
    if sections[b"HEAD"] != b"\x01\x00\x05\x00":
        raise ValueError("Expected S3D v1.5")
    data = sections[b"VERT"]
    count, = unpack_from("<I", data)
    vertices = []
    offset = 4
    for _ in range(count):
        flags, number, fmt = unpack_from("<HHI", data, offset)
        if flags or fmt != 0x80004001:
            raise ValueError("Unsupported portal vertex format")
        offset += 8
        vertices.append(list(VERTEX.iter_unpack(data[offset:offset + number * VERTEX.size])))
        offset += number * VERTEX.size

    data = sections[b"INDX"]
    count, = unpack_from("<I", data)
    indices = []
    offset = 4
    for _ in range(count):
        flags, stride, number = unpack_from("<HHH", data, offset)
        if flags or stride != 2:
            raise ValueError("Unsupported portal index format")
        offset += 6
        indices.append(unpack_from(f"<{number}H", data, offset))
        offset += number * 2

    data = sections[b"PRIM"]
    count, = unpack_from("<I", data)
    primitives = []
    offset = 4
    for _ in range(count):
        rows, = unpack_from("<H", data, offset)
        offset += 2
        primitives.append([unpack_from("<III", data, offset + 12 * row) for row in range(rows)])
        offset += 12 * rows

    materials = material_ids(sections[b"MATS"])
    data = sections[b"ANIM"]
    frames, _, _, _, _, count = unpack_from("<HHHIfH", data)
    if frames != 1:
        raise ValueError("Expected a fixed single-frame portal mesh")
    offset = 16
    for _ in range(count):
        name_size, flags = unpack_from("<BB", data, offset)
        offset += 2 + name_size
        v, i, p, m = unpack_from("<4H", data, offset)
        offset += 8
        if len(materials[m]) != 1:
            raise ValueError("Expected one material per portal mesh group")
        for kind, start, number in primitives[p]:
            if kind != 0 or number % 3 or start + number > len(indices[i]):
                raise ValueError("Expected portal triangle list")
            for k in range(start, start + number, 3):
                yield materials[m][0], tuple(vertices[v][index] for index in indices[i][k:k + 3])
