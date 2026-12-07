"""Live async 86-byte TCP AstroControlSim 50-antenna virtual server (exact Protocol.h & Antenna.cpp compatibility)."""

from __future__ import annotations

import argparse
import asyncio
import math

from axiom.ecosystem.astrocontrol_adapter import (
    PACKET_SIZE,
    AntennaPacket,
    AstroControlProtocol,
    PacketType,
)


class VirtualArrayServer:
    def __init__(self, n_antennas: int = 50) -> None:
        self.antennas = [
            AntennaPacket(
                packet_type=PacketType.TELEMETRY,
                antenna_id=i,
                azimuth=0.0,
                elevation=45.0,
                pos_x=(i % 7) * 15.0 - 45.0,
                pos_y=(i // 7) * 15.0 - 45.0,
                signal_amp=1.0,
                signal_phase=0.0,
                motor_temp=25.0,
                motor_current=0.5,
                state=0,
            )
            for i in range(n_antennas)
        ]

    async def handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            while True:
                raw = await reader.readexactly(PACKET_SIZE)
                pkt = AstroControlProtocol.unpack(raw)
                if pkt.packet_type == PacketType.CMD_MOVE:
                    targets = self.antennas if pkt.antenna_id == 0 else [a for a in self.antennas if a.antenna_id == pkt.antenna_id]
                    for a in targets:
                        a.az_error = abs(pkt.azimuth - a.azimuth) * 0.01
                        a.el_error = abs(pkt.elevation - a.elevation) * 0.01
                        a.azimuth = pkt.azimuth
                        a.elevation = pkt.elevation
                        a.motor_temp = min(55.0, a.motor_temp + 0.2)
                        a.motor_current = 1.8
                        a.state = 2  # TRACKING
                elif pkt.packet_type == PacketType.CMD_RESET:
                    for a in self.antennas:
                        a.state = 0
                        a.motor_temp = 25.0
                elif pkt.packet_type == PacketType.CMD_GET_TELEMETRY:
                    for a in self.antennas:
                        a.signal_phase = (a.signal_phase + 0.05) % (2.0 * math.pi)
                        writer.write(AstroControlProtocol.pack(a))
                    await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionResetError):
            pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass


async def run_server(host: str = "127.0.0.1", port: int = 9000) -> None:
    arr = VirtualArrayServer(50)
    srv = await asyncio.start_server(arr.handle_client, host, port)
    print(f"[AstroControlSim Virtual 50-Antenna Server] Listening on tcp://{host}:{port} (86-byte Protocol.h)")
    async with srv:
        await srv.serve_forever()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=9000)
    args = ap.parse_args()
    try:
        asyncio.run(run_server(args.host, args.port))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
