from dataclasses import dataclass
from typing import Optional


@dataclass
class PIDLimits:
    min_output: float = float("-inf")
    max_output: float = float("inf")
    min_integral: float = float("-inf")
    max_integral: float = float("inf")


class PIDController:
    def __init__(
        self,
        kp: float = 0.0,
        ki: float = 0.0,
        kd: float = 0.0,
        limits: Optional[PIDLimits] = None,
    ) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.limits = limits or PIDLimits()

        self._integral = 0.0
        self._previous_error: Optional[float] = None

    def reset(self) -> None:
        self._integral = 0.0
        self._previous_error = None

    def update(self, setpoint: float, measurement: float, dt: float) -> float:
        """Compute one PID step using a caller-provided sample time.

        The caller supplies ``dt`` instead of the controller measuring time
        internally. This keeps the PID independent from ROS or wall-clock APIs,
        and lets the node use the correct timing source for the system, such as
        simulation time or message timing.
        """
        error = setpoint - measurement

        proportional = self.kp * error

        if dt > 0.0:
            self._integral += error * dt
            self._integral = self._clamp(
                self._integral,
                self.limits.min_integral,
                self.limits.max_integral,
            )

        integral = self.ki * self._integral

        derivative = 0.0
        if dt > 0.0 and self._previous_error is not None:
            derivative = self.kd * ((error - self._previous_error) / dt)

        self._previous_error = error

        output = proportional + integral + derivative
        return self._clamp(output, self.limits.min_output, self.limits.max_output)

    @staticmethod
    def _clamp(value: float, lower: float, upper: float) -> float:
        return max(lower, min(value, upper))
