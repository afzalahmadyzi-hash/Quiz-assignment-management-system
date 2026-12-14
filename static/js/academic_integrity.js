/**
 * =============================================================================
 * University Quiz & Assignment Management System (QAMS)
 * Academic-Integrity Monitoring & Assessment Timer Engine
 * =============================================================================
 */

(function () {
  'use strict';

  // State configurations populated by quiz template
  const config = window.QAMS_CONFIG || {
    assessmentId: null,
    totalSeconds: 1800,
    endTimeEpochMs: null,
    autoSubmitUrl: '',
    logEventUrl: '/submission/log-event',
    recordWarningUrl: '/submission/record-warning',
    allowedAttempts: 1,
    maxWarnings: 3
  };

  let warningCount = 0;
  let timerInterval = null;
  let hasSubmitted = false;

  // DOM Elements
  const timerDisplay = document.getElementById('qams-timer-countdown');
  const warningCountBadge = document.getElementById('qams-warning-count');
  const assessmentForm = document.getElementById('qams-assessment-form');
  const fullscreenBtn = document.getElementById('qams-fullscreen-btn');
  const warningModalElement = document.getElementById('qams-warning-modal');
  const warningModalMsg = document.getElementById('qams-warning-msg');
  const warningModalTitle = document.getElementById('qams-warning-title');

  let warningModal = null;
  if (warningModalElement && typeof bootstrap !== 'undefined') {
    warningModal = new bootstrap.Modal(warningModalElement);
  }

  // ---------------------------------------------------------------------------
  // 1. API HELPER: LOG ACTIVITY EVENT
  // ---------------------------------------------------------------------------
  function logActivityEvent(eventType, description) {
    if (!config.assessmentId) return;

    fetch(config.logEventUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest'
      },
      body: JSON.stringify({
        assessment_id: config.assessmentId,
        event_type: eventType,
        description: description || ''
      })
    }).catch(err => console.warn('Activity log sync error:', err));
  }

  // ---------------------------------------------------------------------------
  // 2. API HELPER: RECORD WARNING & SHOW ALERT
  // ---------------------------------------------------------------------------
  function recordWarning(warningType, defaultMessage) {
    if (hasSubmitted || !config.assessmentId) return;

    fetch(config.recordWarningUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest'
      },
      body: JSON.stringify({
        assessment_id: config.assessmentId,
        warning_type: warningType,
        warning_message: defaultMessage
      })
    })
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          warningCount = data.warning_count;
          if (warningCountBadge) {
            warningCountBadge.textContent = warningCount;
          }
          showWarningDialog(warningCount, defaultMessage);
          if (data.terminated) {
            hasSubmitted = true;
            alert('This quiz attempt has been terminated because the maximum warning limit was reached. Your marks are zero.');
            window.location.reload();
          }
        }
      })
      .catch(err => {
        warningCount++;
        showWarningDialog(warningCount, defaultMessage);
      });
  }

  function showWarningDialog(count, customMsg) {
    let messageText = customMsg;
    if (count === 1) {
      messageText = "Please remain on the assessment page.";
    } else if (count === 2) {
      messageText = "Leaving the assessment page again may be recorded as an academic-integrity event.";
    } else if (count >= 3) {
      messageText = "Multiple activity events have been recorded. Your teacher may review them.";
    }

    if (warningModal) {
      if (warningModalTitle) warningModalTitle.textContent = `Academic Activity Notice #${count}`;
      if (warningModalMsg) warningModalMsg.textContent = messageText;
      warningModal.show();
    } else {
      alert(`[Warning #${count}] ${messageText}`);
    }
  }

  // ---------------------------------------------------------------------------
  // 3. TAB-SWITCH DETECTION (Visibility API)
  // ---------------------------------------------------------------------------
  document.addEventListener('visibilitychange', function () {
    if (hasSubmitted) return;

    if (document.hidden) {
      logActivityEvent('TAB_SWITCH', 'Student switched browser tab or minimized window.');
      recordWarning('TAB_SWITCH', 'Please remain on the assessment page.');
    } else {
      logActivityEvent('WINDOW_FOCUS', 'Student returned to the assessment window.');
    }
  });

  // ---------------------------------------------------------------------------
  // 4. WINDOW BLUR & FOCUS DETECTION
  // ---------------------------------------------------------------------------
  window.addEventListener('blur', function () {
    if (!hasSubmitted && !document.hidden) {
      logActivityEvent('WINDOW_BLUR', 'Window lost focus.');
    }
  });

  window.addEventListener('focus', function () {
    if (!hasSubmitted) {
      logActivityEvent('WINDOW_FOCUS', 'Window regained focus.');
    }
  });

  // ---------------------------------------------------------------------------
  // 5. COPY, PASTE, CUT RESTRICTIONS & LOGGING
  // ---------------------------------------------------------------------------
  document.addEventListener('copy', function (e) {
    if (hasSubmitted) return;
    e.preventDefault();
    logActivityEvent('COPY_ATTEMPT', 'Attempted to copy assessment content.');
    recordWarning('COPY_ATTEMPT', 'Copying is not allowed during this assessment.');
  });

  document.addEventListener('paste', function (e) {
    if (hasSubmitted) return;
    e.preventDefault();
    logActivityEvent('PASTE_ATTEMPT', 'Attempted to paste external content.');
    recordWarning('PASTE_ATTEMPT', 'Pasting is not allowed during this assessment.');
  });

  document.addEventListener('cut', function (e) {
    if (hasSubmitted) return;
    e.preventDefault();
    logActivityEvent('CUT_ATTEMPT', 'Attempted to cut assessment content.');
  });

  // ---------------------------------------------------------------------------
  // 6. RIGHT-CLICK (CONTEXT MENU) MONITORING
  // ---------------------------------------------------------------------------
  document.addEventListener('contextmenu', function (e) {
    if (hasSubmitted) return;
    e.preventDefault();
    logActivityEvent('RIGHT_CLICK', 'Context menu access attempted.');
  });

  // ---------------------------------------------------------------------------
  // 7. KEYBOARD SHORTCUT MONITORING
  // ---------------------------------------------------------------------------
  document.addEventListener('keydown', function (e) {
    if (hasSubmitted) return;

    const isCtrl = e.ctrlKey || e.metaKey;
    const key = e.key.toLowerCase();

    // Monitor Ctrl+C, Ctrl+V, Ctrl+X, Ctrl+A
    if (isCtrl && ['c', 'v', 'x'].includes(key)) {
      e.preventDefault();
      logActivityEvent('SHORTCUT_ATTEMPT', `Shortcut Ctrl+${key.toUpperCase()} blocked.`);
      recordWarning('SHORTCUT_ATTEMPT', `Keyboard shortcut Ctrl+${key.toUpperCase()} is restricted.`);
    }

    // Monitor common developer shortcut F12, Ctrl+Shift+I
    if (e.key === 'F12' || (isCtrl && e.shiftKey && ['i', 'j', 'c'].includes(key)) || (isCtrl && key === 'u')) {
      logActivityEvent('SHORTCUT_ATTEMPT', `Developer inspect/shortcut (${e.key}) attempted.`);
    }
  });

  // ---------------------------------------------------------------------------
  // 8. FULLSCREEN MODE TOGGLE & EXIT MONITORING
  // ---------------------------------------------------------------------------
  if (fullscreenBtn) {
    fullscreenBtn.addEventListener('click', function () {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().then(() => {
          logActivityEvent('FULLSCREEN_ENTER', 'Entered fullscreen mode.');
        }).catch(err => console.log('Fullscreen error:', err));
      } else {
        document.exitFullscreen();
      }
    });
  }

  document.addEventListener('fullscreenchange', function () {
    if (hasSubmitted) return;

    if (!document.fullscreenElement) {
      logActivityEvent('FULLSCREEN_EXIT', 'Fullscreen exited.');
      recordWarning('FULLSCREEN_EXIT', 'Please return to fullscreen mode.');
    }
  });

  // ---------------------------------------------------------------------------
  // 9. TIMER ENGINE & AUTO-SUBMISSION
  // ---------------------------------------------------------------------------
  function initializeTimer() {
    let remainingSeconds = config.totalSeconds;

    // Use server epoch if provided (prevents browser refresh reset)
    if (config.endTimeEpochMs) {
      const nowMs = Date.now();
      remainingSeconds = Math.max(0, Math.floor((config.endTimeEpochMs - nowMs) / 1000));
    } else {
      // Local storage fallback for attempt continuity
      const storageKey = `qams_quiz_start_${config.assessmentId}`;
      const savedStart = localStorage.getItem(storageKey);
      if (savedStart) {
        const elapsed = Math.floor((Date.now() - parseInt(savedStart, 10)) / 1000);
        remainingSeconds = Math.max(0, config.totalSeconds - elapsed);
      } else {
        localStorage.setItem(storageKey, Date.now().toString());
      }
    }

    updateTimerDisplay(remainingSeconds);

    timerInterval = setInterval(() => {
      remainingSeconds--;
      if (remainingSeconds <= 0) {
        clearInterval(timerInterval);
        handleTimerExpiration();
      } else {
        updateTimerDisplay(remainingSeconds);
      }
    }, 1000);
  }

  function updateTimerDisplay(seconds) {
    if (!timerDisplay) return;

    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    const formatted = `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    timerDisplay.textContent = formatted;

    if (seconds <= 60) {
      timerDisplay.className = 'timer-countdown critical';
    } else if (seconds <= 300) {
      timerDisplay.className = 'timer-countdown warning';
    } else {
      timerDisplay.className = 'timer-countdown';
    }
  }

  function handleTimerExpiration() {
    if (hasSubmitted) return;
    hasSubmitted = true;

    if (timerDisplay) timerDisplay.textContent = '00:00';
    logActivityEvent('SUBMISSION', 'Timer expired: Initiating automatic submission.');

    alert('Time has expired! Your assessment attempt is being submitted automatically.');

    // Auto submit form
    if (assessmentForm) {
      const autoFlag = document.getElementById('is_auto_submit_input');
      if (autoFlag) autoFlag.value = '1';

      assessmentForm.submit();
    }
  }

  // Intercept normal submission
  if (assessmentForm) {
    assessmentForm.addEventListener('submit', function () {
      hasSubmitted = true;
      if (timerInterval) clearInterval(timerInterval);
      localStorage.removeItem(`qams_quiz_start_${config.assessmentId}`);
    });
  }

  // Initialize on load
  document.addEventListener('DOMContentLoaded', function () {
    logActivityEvent('PAGE_OPENED', 'Assessment page loaded.');
    if (timerDisplay) {
      initializeTimer();
    }
  });

})();
