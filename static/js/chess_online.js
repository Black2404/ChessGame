function startOnlineChess(room_id) {
    const socket = io();
    const boardDiv = document.getElementById("board");
    const status = document.getElementById("status");
    const replayBtn = document.getElementById("replay-btn");
    let selected = null;
    let gameOver = false; // trạng thái kết thúc ván

    // Tham gia phòng
    socket.emit("join", { room: room_id });

    // Thông báo người chơi join
    socket.on("message", data => {
        status.innerText = data.msg;
    });

    // Cập nhật nước đi từ đối thủ
    socket.on("move", data => {
        status.innerText = "Nước đi: " + data.move;
    });

    // Cập nhật bàn cờ theo FEN
    socket.on("update_board", data => {
        renderBoardFromFEN(data.fen);
    });

    // Khi trận kết thúc
    socket.on("game_over", data => {
        status.innerText = "Trận đấu kết thúc: " + data.result;
        alert("Trận đấu kết thúc: " + data.result);
        gameOver = true; // khóa bàn
        replayBtn.style.display = "inline-block"; // hiện nút chơi lại
    });

    // Render board mặc định (trống)
    renderBoardFromFEN("8/8/8/8/8/8/8/8");

    // ----------------- HÀM -----------------
    function renderBoardFromFEN(fen) {
        const boardArr = fenToBoardArray(fen);
        const pieceMap = {
            "P": "wp", "R": "wr", "N": "wn", "B": "wb", "Q": "wq", "K": "wk",
            "p": "bp", "r": "br", "n": "bn", "b": "bb", "q": "bq", "k": "bk",
            ".": "empty"
        };

        boardDiv.innerHTML = "";
        for (let r = 0; r < 8; r++) {
            const rowDiv = document.createElement("div");
            rowDiv.className = "row";
            for (let f = 0; f < 8; f++) {
                const cell = document.createElement("div");
                cell.className = "cell " + ((r + f) % 2 === 0 ? "white" : "black");

                const piece = boardArr[r][f];
                const imgName = pieceMap[piece];
                if (imgName !== "empty") {
                    const img = document.createElement("img");
                    img.src = `/static/images/${imgName}.png`;
                    img.style.width = "100%";
                    img.style.height = "100%";
                    cell.appendChild(img);
                }

                cell.onclick = () => onCellClick(r, f);
                rowDiv.appendChild(cell);
            }
            boardDiv.appendChild(rowDiv);
        }
    }

    function fenToBoardArray(fen) {
        const rows = fen.split(" ")[0].split("/");
        const board = [];
        for (let r of rows) {
            const rowArr = [];
            for (let c of r) {
                if (!isNaN(c)) {
                    for (let i = 0; i < parseInt(c); i++) rowArr.push(".");
                } else {
                    rowArr.push(c);
                }
            }
            board.push(rowArr);
        }
        return board;
    }

    // Chuyển row,col -> ký hiệu ô (e2, e4, ...)
    function rcToSquare(row, col) {
        const files = ['a','b','c','d','e','f','g','h'];
        return files[col] + (8 - row);
    }

    function onCellClick(row, col) {
        if (gameOver) return; // không đi tiếp sau khi ván kết thúc

        if (!selected) {
            selected = { row, col };
            status.innerText = `Đã chọn ô (${row},${col})`;
        } else {
            const from = rcToSquare(selected.row, selected.col);
            const to = rcToSquare(row, col);
            const move = from + to; // ví dụ e2e4
            socket.emit("move", { room: room_id, move });
            selected = null;
        }
    }

    // Nút "Chơi lại"
    replayBtn.onclick = () => {
        socket.emit("restart_game", { room: room_id });
        replayBtn.style.display = "none";
        gameOver = false;
        status.innerText = "Đang khởi tạo lại ván mới...";
    };

    // Nhận FEN mới khi khởi động lại
    socket.on("restart_board", data => {
        renderBoardFromFEN(data.fen);
        status.innerText = "Ván mới đã bắt đầu!";
    });
}
