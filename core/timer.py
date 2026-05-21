from enum import Enum, auto
import time


class Stage(Enum):
    FOCUS = auto()
    SHORT_BREAK = auto()
    LONG_BREAK = auto()


STATE_IDLE = "idle"
STATE_RUNNING = "running"
STATE_PAUSED = "paused"
STATE_FINISHED = "finished"


class PomodoroTimer:
    def __init__(self, config):
        self.config = config
        self.stage = Stage.FOCUS
        self.state = STATE_IDLE
        self._remaining = 0
        self._end_time = 0
        self._paused_remaining = 0
        self.pomodoro_count = 0

        self.on_tick = None
        self.on_finish = None
        self.on_stage_change = None

    @property
    def remaining(self):
        if self.state == STATE_RUNNING:
            return max(0, int(self._end_time - time.time()))
        return self._paused_remaining if self.state == STATE_PAUSED else self._remaining

    def _duration(self):
        if self.stage == Stage.FOCUS:
            return self.config.get("focus_duration")
        elif self.stage == Stage.LONG_BREAK:
            return self.config.get("long_break")
        return self.config.get("short_break")

    def _next_stage(self):
        if self.stage == Stage.FOCUS:
            self.pomodoro_count += 1
            if self.pomodoro_count % self.config.get("long_break_interval") == 0:
                return Stage.LONG_BREAK
            return Stage.SHORT_BREAK
        return Stage.FOCUS

    def start(self):
        if self.state == STATE_RUNNING:
            return
        if self.state == STATE_PAUSED:
            self._end_time = time.time() + self._paused_remaining
            self.state = STATE_RUNNING
            return
        self._remaining = self._duration()
        self._end_time = time.time() + self._remaining
        self.state = STATE_RUNNING

    def pause(self):
        if self.state != STATE_RUNNING:
            return
        self._paused_remaining = max(0, int(self._end_time - time.time()))
        self.state = STATE_PAUSED

    def reset(self):
        self.state = STATE_IDLE
        self._remaining = self._duration()
        self._paused_remaining = 0
        self._end_time = 0

    def skip(self):
        self._remaining = 0
        self._end_time = time.time()

    def tick(self):
        if self.state != STATE_RUNNING:
            return
        rem = self.remaining
        if self.on_tick:
            self.on_tick(rem)
        if rem <= 0:
            self._finish()

    def _finish(self):
        self.state = STATE_FINISHED
        if self.on_finish:
            self.on_finish(self.stage)
        self.stage = self._next_stage()
        self._remaining = self._duration()
        self._paused_remaining = 0
        self.state = STATE_IDLE
        if self.on_stage_change:
            self.on_stage_change(self.stage)
