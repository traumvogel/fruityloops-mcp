"""MIDI interface for FL Studio MCP server using mido library."""

import logging
from typing import Any

import mido

logger = logging.getLogger(__name__)


class MIDIInterface:
    """Interface for MIDI communication using mido library."""

    def __init__(self, port_name: str = "FLStudio_MIDI"):
        """Initialize MIDI interface.

        Args:
            port_name: Name of the MIDI port to connect to
        """
        self.port_name = port_name
        self._output_port: mido.ports.BaseOutput | None = None
        self._input_port: mido.ports.BaseInput | None = None
        self._connected_output_name: str | None = None
        self._connected_input_name: str | None = None
        self._is_connected = False

    @property
    def is_connected(self) -> bool:
        """Check if MIDI ports are connected."""
        return self._is_connected

    @property
    def connected_output_name(self) -> str | None:
        """Get the currently connected MIDI output port name."""
        return self._connected_output_name

    @property
    def connected_input_name(self) -> str | None:
        """Get the currently connected MIDI input port name."""
        return self._connected_input_name

    @staticmethod
    def _resolve_port_name(target_name: str, available_names: list[str]) -> str | None:
        """Resolve a MIDI port name from available names using exact and fuzzy matching."""
        if not available_names:
            return None

        # 1) Exact match first.
        if target_name in available_names:
            return target_name

        lower_target = target_name.lower()

        # 2) Case-insensitive exact match.
        for name in available_names:
            if name.lower() == lower_target:
                return name

        # 3) Common indexed naming (e.g. "FLStudio_MIDI 0/1").
        prefix_with_space = f"{lower_target} "
        for name in available_names:
            if name.lower().startswith(prefix_with_space):
                return name

        # 4) Generic prefix match, then 5) substring match.
        for name in available_names:
            if name.lower().startswith(lower_target):
                return name
        for name in available_names:
            if lower_target in name.lower():
                return name

        return None

    def connect(self) -> bool:
        """Connect to MIDI ports.

        Returns:
            True if connection successful, False otherwise
        """
        if self._is_connected:
            return True

        try:
            # Check if port exists in available ports
            output_ports = mido.get_output_names()
            input_ports = mido.get_input_names()
            resolved_output_name = self._resolve_port_name(self.port_name, output_ports)
            resolved_input_name = self._resolve_port_name(self.port_name, input_ports)

            if not resolved_output_name:
                logger.warning(
                    f"Output port '{self.port_name}' not found. Available: {output_ports}"
                )
                return False

            if not resolved_input_name:
                logger.warning(f"Input port '{self.port_name}' not found. Available: {input_ports}")
                return False

            # Open ports
            self._output_port = mido.open_output(resolved_output_name)
            self._input_port = mido.open_input(resolved_input_name)
            self._connected_output_name = resolved_output_name
            self._connected_input_name = resolved_input_name
            self._is_connected = True
            logger.info(
                f"Connected to MIDI ports (configured='{self.port_name}', "
                f"output='{resolved_output_name}', input='{resolved_input_name}')"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to connect to MIDI port: {e}")
            return False

    def disconnect(self) -> None:
        """Disconnect from MIDI ports."""
        if not self._is_connected:
            return

        try:
            if self._output_port:
                self._output_port.close()
                self._output_port = None

            if self._input_port:
                self._input_port.close()
                self._input_port = None

            self._is_connected = False
            self._connected_output_name = None
            self._connected_input_name = None
            logger.info(f"Disconnected from MIDI port: {self.port_name}")

        except Exception as e:
            logger.error(f"Error disconnecting from MIDI port: {e}")

    def send_note_on(self, note: int, velocity: int = 64, channel: int = 0) -> bool:
        """Send MIDI note on message.

        Args:
            note: MIDI note number (0-127)
            velocity: Note velocity (0-127)
            channel: MIDI channel (0-15)

        Returns:
            True if message sent successfully, False otherwise
        """
        if not self._is_connected or not self._output_port:
            logger.warning("Cannot send note_on: MIDI not connected")
            return False

        try:
            msg = mido.Message("note_on", note=note, velocity=velocity, channel=channel)
            self._output_port.send(msg)
            return True
        except mido.ports.PortNotOpenError:
            self._is_connected = False
            logger.error("MIDI port is not open")
            return False
        except Exception as e:
            logger.error(f"Error sending note_on: {e}")
            return False

    def send_note_off(self, note: int, velocity: int = 64, channel: int = 0) -> bool:
        """Send MIDI note off message.

        Args:
            note: MIDI note number (0-127)
            velocity: Note velocity (0-127)
            channel: MIDI channel (0-15)

        Returns:
            True if message sent successfully, False otherwise
        """
        if not self._is_connected or not self._output_port:
            logger.warning("Cannot send note_off: MIDI not connected")
            return False

        try:
            msg = mido.Message("note_off", note=note, velocity=velocity, channel=channel)
            self._output_port.send(msg)
            return True
        except mido.ports.PortNotOpenError:
            self._is_connected = False
            logger.error("MIDI port is not open")
            return False
        except Exception as e:
            logger.error(f"Error sending note_off: {e}")
            return False

    def send_control_change(self, control: int, value: int, channel: int = 0) -> bool:
        """Send MIDI control change message.

        Args:
            control: Control number (0-127)
            value: Control value (0-127)
            channel: MIDI channel (0-15)

        Returns:
            True if message sent successfully, False otherwise
        """
        if not self._is_connected or not self._output_port:
            logger.warning("Cannot send control_change: MIDI not connected")
            return False

        try:
            msg = mido.Message("control_change", control=control, value=value, channel=channel)
            self._output_port.send(msg)
            return True
        except Exception as e:
            logger.error(f"Error sending control_change: {e}")
            return False

    def send_program_change(self, program: int, channel: int = 0) -> bool:
        """Send MIDI program change message.

        Args:
            program: Program number (0-127)
            channel: MIDI channel (0-15)

        Returns:
            True if message sent successfully, False otherwise
        """
        if not self._is_connected or not self._output_port:
            logger.warning("Cannot send program_change: MIDI not connected")
            return False

        try:
            msg = mido.Message("program_change", program=program, channel=channel)
            self._output_port.send(msg)
            return True
        except Exception as e:
            logger.error(f"Error sending program_change: {e}")
            return False

    def send_pitch_bend(self, pitch: int, channel: int = 0) -> bool:
        """Send MIDI pitch bend message.

        Args:
            pitch: Pitch bend value (-8192 to 8191)
            channel: MIDI channel (0-15)

        Returns:
            True if message sent successfully, False otherwise
        """
        if not self._is_connected or not self._output_port:
            logger.warning("Cannot send pitch_bend: MIDI not connected")
            return False

        try:
            msg = mido.Message("pitchwheel", pitch=pitch, channel=channel)
            self._output_port.send(msg)
            return True
        except Exception as e:
            logger.error(f"Error sending pitch_bend: {e}")
            return False

    def list_ports(self) -> dict[str, list[str]]:
        """List available MIDI ports.

        Returns:
            Dictionary with 'input' and 'output' keys containing lists of port names
        """
        return {"input": mido.get_input_names(), "output": mido.get_output_names()}

    def __enter__(self) -> "MIDIInterface":
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Context manager exit."""
        self.disconnect()
