OPCODES = {
    "PING": 1,
    "PONG": 2,
    "JOIN_GROUP": 10,
    "SEND_MESSAGE": 20,
}


def parse_opcode(name):
    return OPCODES.get(name)
