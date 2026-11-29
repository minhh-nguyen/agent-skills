// quiz.js — shared behaviour for lesson and course pages. No libraries; works via file://.
// Click-to-answer (.quiz/.bq with data-answer), radio quizzes (.quiz[data-quiz]),
// numeric checks (.calc-check) and saved "lesson complete" boxes ([data-progress]).
(function () {
    "use strict";

    function shuffled(items) {
        var a = Array.from(items);
        for (var i = a.length - 1; i > 0; i--) {
            var j = Math.floor(Math.random() * (i + 1));
            var t = a[i];
            a[i] = a[j];
            a[j] = t;
        }
        return a;
    }

    // New order on every load. Left alone: data-fixed (the explanation names a position)
    // and True/False.
    function shuffle(quiz, options) {
        var isTrueFalse = Array.from(options).some(function (o) {
            return /^(true|false)\b/i.test(o.textContent.trim());
        });
        if (quiz.hasAttribute("data-fixed") || options.length < 2 || isTrueFalse) return;
        var parent = options[0].parentNode;
        var after = options[options.length - 1].nextSibling;
        shuffled(options).forEach(function (o) {
            parent.insertBefore(o, after);
            parent.insertBefore(document.createTextNode("\n"), after);
        });
    }

    document.querySelectorAll(".quiz[data-answer], .bq[data-answer]").forEach(function (quiz) {
        var opts = Array.from(quiz.querySelectorAll("button.opt"));
        var right = opts[parseInt(quiz.dataset.answer, 10)]; // taken before shuffling
        shuffle(quiz, opts);
        opts.forEach(function (btn) {
            btn.addEventListener("click", function () {
                opts.forEach(function (b) {
                    b.disabled = true;
                });
                if (right) right.classList.add("right");
                if (btn !== right) btn.classList.add("wrong");
                quiz.classList.add("done");
            });
        });
    });

    document.querySelectorAll(".quiz[data-quiz]").forEach(function (quiz) {
        var button = quiz.querySelector("[data-check]");
        var feedback = quiz.querySelector(".feedback");
        var explain = quiz.querySelector(".explain");
        var labels = quiz.querySelectorAll(".options label");
        shuffle(quiz, labels);
        if (!button || !feedback || !quiz.dataset.answer) return;
        button.addEventListener("click", function () {
            var picked = quiz.querySelector("input[type=radio]:checked");
            if (!picked) {
                feedback.textContent = "Pick an answer first.";
                feedback.className = "feedback bad-text";
                return;
            }
            var ok = picked.value === quiz.dataset.answer;
            feedback.textContent = ok ? "Correct." : "Not yet — re-read the relevant part and try again.";
            feedback.className = "feedback " + (ok ? "ok-text" : "bad-text");
            labels.forEach(function (label) {
                label.classList.toggle("picked", label.contains(picked));
            });
            if (ok && explain) explain.hidden = false;
        });
    });

    document.querySelectorAll(".calc-check").forEach(function (box) {
        var input = box.querySelector("input");
        var feedback = box.querySelector(".feedback");
        function check() {
            var value = parseFloat(input.value.replace(/\s/g, "").replace(",", "."));
            var ok = Math.abs(value - parseFloat(box.dataset.num)) <= parseFloat(box.dataset.tol) + 1e-9;
            feedback.textContent = isNaN(value) ? "Type a number first." : ok ? "Correct." : "Not yet.";
            feedback.className = "feedback " + (ok ? "ok-text" : "bad-text");
        }
        box.querySelector("button").addEventListener("click", check);
        input.addEventListener("keydown", function (e) {
            if (e.key === "Enter") check();
        });
    });

    // Same storage key as the old course.js, so ticked lessons stay ticked.
    var KEY = "hcsd-learn-progress-v1";
    var state = {};
    try {
        state = JSON.parse(localStorage.getItem(KEY) || "{}");
    } catch (e) {}
    var boxes = document.querySelectorAll("[data-progress]");
    function updateProgress() {
        var done = document.querySelectorAll("[data-progress]:checked").length;
        var bar = document.querySelector("[data-progress-bar]");
        var label = document.querySelector("[data-progress-label]");
        if (bar) bar.style.width = boxes.length ? (100 * done) / boxes.length + "%" : "0%";
        if (label) label.textContent = done + "/" + boxes.length;
    }
    boxes.forEach(function (box) {
        box.checked = Boolean(state[box.dataset.progress]);
        box.addEventListener("change", function () {
            state[box.dataset.progress] = box.checked;
            try {
                localStorage.setItem(KEY, JSON.stringify(state));
            } catch (e) {}
            updateProgress();
        });
    });
    updateProgress();
})();
