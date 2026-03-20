// Basic client-side proctoring: capture webcam frames and send to server.
(function () {
    const video = document.getElementById("proctor-video");
    const statusBox = document.getElementById("proctor-status");
    const sessionId = document.getElementById("proctor-session-id")?.value;
    if (!video || !sessionId) return;

    const frameInterval = parseFloat(document.getElementById("frame-interval")?.value || "1.0") * 1000;
    let stream;
    let lastSent = 0;

    const csrfToken = document.querySelector('input[name="csrfmiddlewaretoken"]')?.value;

    function setStatus(text, level = "secondary") {
        statusBox.textContent = text;
        statusBox.className = `alert alert-${level} py-2`;
    }

    async function initCamera() {
        try {
            stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
            video.srcObject = stream;
            setStatus("Camera active. Proctoring in progress.", "success");
            requestAnimationFrame(captureFrame);
        } catch (err) {
            setStatus("Camera permission denied.", "danger");
            console.error(err);
        }
    }

    function captureFrame(timestamp) {
        if (!stream) return;
        if (timestamp - lastSent >= frameInterval) {
            lastSent = timestamp;
            sendFrame();
        }
        requestAnimationFrame(captureFrame);
    }

    function sendFrame() {
        const track = stream.getVideoTracks()[0];
        const imageCapture = new ImageCapture(track);
        imageCapture.grabFrame().then(bitmap => {
            const canvas = document.createElement("canvas");
            canvas.width = bitmap.width;
            canvas.height = bitmap.height;
            const ctx = canvas.getContext("2d");
            ctx.drawImage(bitmap, 0, 0);
            const dataUrl = canvas.toDataURL("image/jpeg", 0.7);
            postFrame(dataUrl);
        }).catch(err => console.error("Frame grab failed", err));
    }

    function postFrame(dataUrl) {
        fetch(`/proctoring/session/${sessionId}/ingest/`, {
            method: "POST",
            headers: {
                "X-CSRFToken": csrfToken,
                "Content-Type": "application/x-www-form-urlencoded",
            },
            body: new URLSearchParams({ frame: dataUrl }).toString(),
        })
            .then(r => r.json())
            .then(data => {
                if (data.status === "flagged") {
                    setStatus("Flagged for review. Continue the exam.", "danger");
                } else if (data.events?.length) {
                    setStatus(`Events: ${data.events.map(e => e.message).join(", ")}`, "warning");
                }
            })
            .catch(err => console.error("post frame error", err));
    }

    // Detect tab blur / screen exit
    window.addEventListener("blur", () => {
        fetch(`/proctoring/session/${sessionId}/screen-exit/`, {
            method: "POST",
            headers: { "X-CSRFToken": csrfToken },
        }).catch(() => {});
    });

    initCamera();
})();
