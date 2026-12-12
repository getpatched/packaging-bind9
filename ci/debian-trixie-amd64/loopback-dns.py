import socket
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor


NAME = "getpatched-test.invalid."
ADDRESS = "192.0.2.42"
QUESTION = b"\x0fgetpatched-test\x07invalid\x00\x00\x01\x00\x01"


def answer_query(server):
    query, client = server.recvfrom(512)
    if len(query) < 12:
        raise RuntimeError("DNS client sent an incomplete header")
    identifier, flags, questions, _, _, _ = struct.unpack("!6H", query[:12])
    if questions != 1 or query[12:12 + len(QUESTION)] != QUESTION:
        raise RuntimeError("DNS client did not send the expected A question")

    answer_flags = 0x8400 | (flags & 0x0100)
    header = struct.pack("!6H", identifier, answer_flags, 1, 1, 0, 0)
    answer = struct.pack("!HHHIH4s", 0xC00C, 1, 1, 60, 4, socket.inet_aton(ADDRESS))
    server.sendto(header + QUESTION + answer, client)


def query_answer(server, executor, command):
    result = executor.submit(
        subprocess.run, command, check=True, stdout=subprocess.PIPE, text=True, timeout=5,
    )
    try:
        try:
            answer_query(server)
        except TimeoutError:
            # Report a client error (for example unsupported options) before a socket timeout.
            result.result()
            raise
        return result.result().stdout.strip()
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        raise RuntimeError(f"{command[0]} failed: {error}; stdout={error.stdout!r}") from error


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.settimeout(4)
        server.bind(("127.0.0.1", 0))
        address, port = server.getsockname()
        with ThreadPoolExecutor(max_workers=1) as executor:
            dig_output = query_answer(
                server, executor,
                ["dig", "-r", f"@{address}", "-p", str(port), "+noedns", "+short",
                 "+tries=1", "+time=2", NAME, "A"],
            )
            if dig_output != ADDRESS:
                raise RuntimeError(f"dig returned {dig_output!r}, expected {ADDRESS!r}")
            host_output = query_answer(
                server, executor,
                ["host", "-p", str(port), "-R", "1", "-W", "2", "-t", "A", NAME, address],
            )
            expected = f"{NAME[:-1]} has address {ADDRESS}"
            records = [line for line in host_output.splitlines() if f"{NAME[:-1]} has address " in line]
            if records != [expected]:
                raise RuntimeError(f"host returned {host_output!r}, expected record {expected!r}")
    print("Installed dig and host resolved the expected DNS record over loopback.")


if __name__ == "__main__":
    main()
