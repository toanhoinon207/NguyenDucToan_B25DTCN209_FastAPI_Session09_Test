from fastapi import FastAPI, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from datetime import datetime
from pydantic import BaseModel, Field

app = FastAPI()
tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]

class Ticket(BaseModel):
    movie_name: str = Field(..., min_length = 1)
    room_code: str = Field(..., min_length = 1)
    quantity: int= Field(..., ge = 1, le = 10)

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code = 422,
        content = {
            "statusCode": 422,
            "message": "Dữ liệu không hợp lệ",
            "data": None,
            "error": exc.errors(),
            "timestamp": datetime.now().isoformat(timespec="seconds") + "Z",
            "path": request.url.path
        }
    )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code = exc.status_code,
        content = {
            "statusCode": exc.status_code,
            "message": exc.detail["message"],
            "data": None,
            "error": exc.detail["error"],
            "timestamp": datetime.now().isoformat(timespec="seconds") + "Z",
            "path": request.url.path
        }
    )

@app.get("/tickets")
def get_tickets():
    return {
        "statusCode": 200,
        "message": "Lấy danh sách vé thành công!",
        "data": tickets_db,
        "error": None,
        "timestamp": datetime.now().isoformat(timespec="seconds") + "Z",
        "path": "/tickets"
    }

@app.post("/tickets", status_code = status.HTTP_201_CREATED)
def create_ticket(ticket: Ticket):
    for t in tickets_db:
        if t["movie_name"].lower() == ticket.movie_name.lower() and t["room_code"].lower() == ticket.room_code.lower():
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = {
                    "message": "Lỗi: Vé xem phim tại phòng chiếu này đã được đặt!",
                    "error": "ERR-CINE-01: Ticket conflict for movie and room combination."
                }            
            )
    new_ticket = {
        "id": len(tickets_db) + 1,
        **ticket.model_dump(),
        "status": "confirmed",
        "created_at": datetime.now().isoformat(timespec="seconds") + "Z",
    }
    tickets_db.append(new_ticket)
    return {
        "statusCode": 201,
        "message": "Đặt vé thành công!",
        "data": new_ticket,
        "error": None,
        "timestamp": datetime.now().isoformat(timespec="seconds") + "Z",
        "path": "/tickets"
    }

@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int):
    for ticket in tickets_db:
        if ticket["id"] == ticket_id:
            tickets_db.remove(ticket)
            return {
                "statusCode": 200,
                "message": "Hủy vé thành công!",
                "data": None,
                "error": None,
                "timestamp": datetime.now().isoformat(timespec="seconds") + "Z",
                "path": f"/tickets/{ticket_id}"
            }
    raise HTTPException(
        status_code = 404,
        detail = {
            "message": "Lỗi: Không tìm thấy mã vé yêu cầu!",
            "error": "ERR-CINE-02: Ticket ID does not exist."
        }
    )
