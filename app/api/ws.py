from __future__ import annotations
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, List

router = APIRouter(prefix="/ws", tags=["ws"])

class ConnectionGroup:
    def __init__(self):
        self._connections: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self._connections.append(ws)

    def remove(self, ws: WebSocket):
        if ws in self._connections:
            self._connections.remove(ws)

    async def broadcast(self, message: dict):
        living = []
        for ws in self._connections:
            try:
                await ws.send_json(message)
                living.append(ws)
            except Exception:
                pass
        self._connections = living

class Hub:
    def __init__(self):
        self.instructors: Dict[str, ConnectionGroup] = {}
        self.students: Dict[str, ConnectionGroup] = {}

    def _get(self, mapping: Dict[str, ConnectionGroup], code: str) -> ConnectionGroup:
        if code not in mapping:
            mapping[code] = ConnectionGroup()
        return mapping[code]

    def instructors_group(self, code: str) -> ConnectionGroup:
        return self._get(self.instructors, code)

    def students_group(self, code: str) -> ConnectionGroup:
        return self._get(self.students, code)

hub = Hub()

@router.websocket("/session/{session_code}/instructor")
async def ws_instructor(ws: WebSocket, session_code: str):
    group = hub.instructors_group(session_code)
    await group.connect(ws)
    try:
        while True:
            data = await ws.receive_json()
            # echo for now / simple relay to students
            await hub.students_group(session_code).broadcast({"type": "instructor", **data})
    except WebSocketDisconnect:
        group.remove(ws)

@router.websocket("/session/{session_code}/student")
async def ws_student(ws: WebSocket, session_code: str):
    group = hub.students_group(session_code)
    await group.connect(ws)
    try:
        while True:
            data = await ws.receive_json()
            await hub.instructors_group(session_code).broadcast({"type": "student", **data})
    except WebSocketDisconnect:
        group.remove(ws)
