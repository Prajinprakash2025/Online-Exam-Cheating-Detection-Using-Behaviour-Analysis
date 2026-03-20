// Countdown timer with auto-submit when exam window ends.
(function () {
    const endInput = document.getElementById("exam-end-time");
    const nowInput = document.getElementById("exam-now");
    const timerEl = document.getElementById("exam-timer");
    const form = document.getElementById("exam-form");

    if (!endInput || !timerEl || !form) return;

    const serverNow = new Date(nowInput.value || new Date());
    const endTime = new Date(endInput.value);
    // Sync local clock drift by using server-provided now as offset
    const skew = serverNow.getTime() - Date.now();

    const tick = () => {
        const now = new Date(Date.now() + skew);
        const diff = endTime - now;
        if (diff <= 0) {
            timerEl.textContent = "00:00";
            form.submit();
            return;
        }
        const mins = Math.floor(diff / 60000);
        const secs = Math.floor((diff % 60000) / 1000);
        timerEl.textContent = `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
        requestAnimationFrame(tick);
    };

    tick();
})();
