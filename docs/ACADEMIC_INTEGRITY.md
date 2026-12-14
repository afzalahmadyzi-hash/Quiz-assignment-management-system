# Academic Integrity Monitoring & Timer Blueprint

This document details the architecture and operational flow of the **Academic Integrity Monitoring System** and the **Timed Assessment Engine** in QAMS.

---

## 1. Monitoring Architecture Overview

```
                      Student Starts Timed Quiz
                                 |
                                 v
                 Client-Side Event Observers Active
                                 |
        +---------------+--------+--------+---------------+
        |               |                 |               |
        v               v                 v               v
    Tab Switch      Window Blur      Copy / Paste     Fullscreen
 (visibilitychange)   (blur)       (Ctrl+C, Ctrl+V)      Exit
        |               |                 |               |
        +---------------+--------+--------+---------------+
                                 |
                                 v
                     Asynchronous API Dispatch
               (/submission/log-event & record-warning)
                                 |
                                 v
                   PostgreSQL Database Storage
                   (activity_logs & warnings)
                                 |
                                 v
                     On-Screen Warning Dialog
                  (Warning 1, Warning 2, Warning 3)
                                 |
                                 v
                     Teacher Review Dashboard
                     (/teacher/activity-logs)
```

---

## 2. Monitored Event Types & Mechanisms

### 2.1 Tab Switching (`TAB_SWITCH`)
- **API**: W3C Page Visibility API (`document.addEventListener('visibilitychange', ...)`)
- **Trigger**: When `document.hidden` is `true` (user switches tabs or minimizes the window).
- **Action**: Sends `TAB_SWITCH` to the server and increments the student's warning counter.
- **On Return**: Logs `WINDOW_FOCUS` when `document.hidden` becomes `false`.

### 2.2 Window Blur & Focus (`WINDOW_BLUR` / `WINDOW_FOCUS`)
- **API**: `window.addEventListener('blur', ...)` and `window.addEventListener('focus', ...)`
- **Behavior**: Detects when the assessment window loses focus (e.g. application switching or notification interaction).
- **Design Principle**: Treated as an activity event, acknowledging that OS notifications or legitimate system popups can trigger window blur.

### 2.3 Clipboard Restrictions (`COPY_ATTEMPT`, `PASTE_ATTEMPT`, `CUT_ATTEMPT`)
- **API**: `document.addEventListener('copy')`, `'paste'`, `'cut'`
- **Action**: Event default behavior is prevented (`e.preventDefault()`).
- **Response**: The student receives an in-browser notification: *"Copy/paste is not allowed during this assessment."*

### 2.4 Right-Click Context Menu (`RIGHT_CLICK`)
- **API**: `document.addEventListener('contextmenu', ...)`
- **Action**: Context menu display is suppressed (`e.preventDefault()`).

### 2.5 Fullscreen Mode Monitoring (`FULLSCREEN_ENTER`, `FULLSCREEN_EXIT`)
- **API**: Fullscreen API (`document.documentElement.requestFullscreen()` and `fullscreenchange`)
- **Trigger**: Exiting fullscreen triggers a `FULLSCREEN_EXIT` log event and a warning prompt requesting the student return to fullscreen mode.

---

## 3. Warning Escalation Sequence (Section 31)

QAMS maintains a warning counter per student per assessment:

| Event Count | Dialog Title | Displayed Message |
| :--- | :--- | :--- |
| **Warning 1** | Academic Activity Notice #1 | *Please remain on the assessment page.* |
| **Warning 2** | Academic Activity Notice #2 | *Leaving the assessment page again may be recorded as an academic-integrity event.* |
| **Warning 3+** | Academic Activity Notice #3 | *Multiple activity events have been recorded. Your teacher may review them.* |

---

## 4. Persistent Countdown Timer Engine (Section 32)

### Synchronization and Browser Refresh Persistence
- The assessment timer is initialized based on the total assessment duration and stored in `localStorage` under `qams_quiz_start_<assessment_id>`.
- **Refresh Protection**: Refreshing or reopening the browser window recalculates the remaining time based on the initial start timestamp. The countdown does not restart.

### Automatic Submission on Expiration
- When remaining seconds reach `00:00`:
  1. The interval timer is halted.
  2. The input fields are disabled.
  3. The hidden input `#is_auto_submit_input` is set to `1`.
  4. The form is submitted to `/submission/quiz-submit/<id>`.
  5. The server flags the submission with status `AUTO_SUBMITTED`.
## Supported browser monitoring

The quiz client records visibility changes, window focus changes, copy/paste/cut attempts, context-menu attempts, restricted keyboard shortcuts, and fullscreen exits. Each warning is persisted server-side, displayed with a live counter, and can terminate an attempt when the configured maximum is reached.

Operating-system-level screenshots cannot be reliably detected by a browser application. QAMS therefore does not claim complete screenshot detection; only browser events that the platform exposes are recorded.
