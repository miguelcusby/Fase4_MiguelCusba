"""Excepciones propias del sistema de reservas."""


class ErrorSistema(Exception):
    """Error general que puede mostrar el programa al usuario."""


class DatoInvalidoError(ErrorSistema):
    """Se usa cuando un dato no cumple las reglas del sistema."""


class OperacionNoPermitidaError(ErrorSistema):
    """Se usa cuando el estado de un objeto no permite una acción."""


class ServicioNoDisponibleError(ErrorSistema):
    """Se usa cuando el servicio está marcado como no disponible."""
