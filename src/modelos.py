"""Clases que representan clientes, servicios y reservas."""

from abc import ABC, abstractmethod
from datetime import datetime
import logging

from excepciones import DatoInvalidoError, OperacionNoPermitidaError, ServicioNoDisponibleError


class Entidad(ABC):
    """Base común para los elementos principales del sistema."""

    def __init__(self, identificador, nombre):
        if not identificador or not str(identificador).strip():
            raise DatoInvalidoError("El identificador es obligatorio.")
        if not nombre or not str(nombre).strip():
            raise DatoInvalidoError("El nombre es obligatorio.")
        self._identificador = str(identificador).strip()
        self._nombre = str(nombre).strip()

    @property
    def identificador(self):
        """Entrega el identificador sin permitir cambiarlo directamente."""
        return self._identificador

    @property
    def nombre(self):
        """Entrega el nombre guardado para la entidad."""
        return self._nombre

    @abstractmethod
    def descripcion(self):
        """Cada entidad concreta presenta su propia descripción."""


class Cliente(Entidad):
    """Guarda los datos básicos de un cliente con validaciones sencillas."""

    def __init__(self, identificador, nombre, correo):
        super().__init__(identificador, nombre)
        self.__correo = correo
        self.validar_datos()

    @property
    def correo(self):
        """Permite consultar el correo después de validarlo."""
        return self.__correo

    def validar_datos(self):
        """Comprueba que el nombre y el correo tengan un formato básico."""
        if len(self.nombre) < 2:
            raise DatoInvalidoError("El nombre del cliente es muy corto.")
        if not self.__correo or "@" not in self.__correo or "." not in self.__correo:
            raise DatoInvalidoError("El correo del cliente no es válido.")

    def descripcion(self):
        """Devuelve los datos principales del cliente."""
        return f"Cliente {self.nombre} ({self.__correo})"


class Servicio(Entidad):
    """Clase base para los servicios ofrecidos por Software FJ."""

    def __init__(self, identificador, nombre, tarifa, disponible=True):
        super().__init__(identificador, nombre)
        self.tarifa = float(tarifa)
        self.disponible = bool(disponible)
        if self.tarifa <= 0:
            raise DatoInvalidoError("La tarifa debe ser mayor que cero.")

    def validar_parametros(self, duracion):
        """Valida la duración que se va a cobrar."""
        if not isinstance(duracion, (int, float)) or duracion <= 0:
            raise DatoInvalidoError("La duración debe ser un número mayor que cero.")

    def _ajustar_costo(self, subtotal, descuento=0.0, impuesto=0.0):
        """Aplica descuento e impuesto, usando valores opcionales."""
        if not 0 <= descuento <= 100:
            raise DatoInvalidoError("El descuento debe estar entre 0 y 100.")
        if not 0 <= impuesto <= 100:
            raise DatoInvalidoError("El impuesto debe estar entre 0 y 100.")
        valor = subtotal * (1 - descuento / 100)
        return round(valor * (1 + impuesto / 100), 2)

    @abstractmethod
    def calcular_costo(self, duracion, descuento=0.0, impuesto=0.0):
        """Calcula el costo; admite total, descuento y/o impuesto."""

    @abstractmethod
    def descripcion(self):
        """Cada servicio concreto informa sus características."""


class ReservaSala(Servicio):
    """Servicio de alquiler de una sala por horas."""

    def __init__(self, identificador, nombre, tarifa, capacidad):
        super().__init__(identificador, nombre, tarifa)
        self.capacidad = int(capacidad)
        if self.capacidad <= 0:
            raise DatoInvalidoError("La capacidad de la sala debe ser positiva.")

    def validar_parametros(self, duracion):
        """En las salas la duración se maneja en horas."""
        super().validar_parametros(duracion)
        if duracion > 12:
            raise DatoInvalidoError("La reserva de una sala no puede superar 12 horas.")

    def calcular_costo(self, duracion, descuento=0.0, impuesto=0.0):
        """Calcula el valor de la sala por cada hora reservada."""
        self.validar_parametros(duracion)
        return self._ajustar_costo(self.tarifa * duracion, descuento, impuesto)

    def descripcion(self):
        """Describe la sala y su capacidad."""
        return f"Sala {self.nombre}, capacidad para {self.capacidad} personas"


class AlquilerEquipo(Servicio):
    """Servicio de alquiler de equipos por día."""

    def __init__(self, identificador, nombre, tarifa, cantidad_disponible):
        super().__init__(identificador, nombre, tarifa)
        self.cantidad_disponible = int(cantidad_disponible)
        if self.cantidad_disponible <= 0:
            raise DatoInvalidoError("Debe haber por lo menos un equipo disponible.")

    def validar_parametros(self, duracion):
        """Para este servicio la duración se expresa en días."""
        super().validar_parametros(duracion)
        if duracion > 30:
            raise DatoInvalidoError("El alquiler no puede superar 30 días.")

    def calcular_costo(self, duracion, descuento=0.0, impuesto=0.0):
        """Calcula el alquiler diario de una unidad de equipo."""
        self.validar_parametros(duracion)
        return self._ajustar_costo(self.tarifa * duracion, descuento, impuesto)

    def descripcion(self):
        """Describe el equipo y las unidades disponibles."""
        return f"Equipo {self.nombre}, unidades disponibles: {self.cantidad_disponible}"


class Asesoria(Servicio):
    """Servicio de asesoría especializada por horas."""

    def __init__(self, identificador, nombre, tarifa, especialista):
        super().__init__(identificador, nombre, tarifa)
        if not especialista or not especialista.strip():
            raise DatoInvalidoError("Debe indicar el nombre del especialista.")
        self.especialista = especialista.strip()

    def validar_parametros(self, duracion):
        """Las asesorías se reservan por horas completas."""
        super().validar_parametros(duracion)
        if not float(duracion).is_integer():
            raise DatoInvalidoError("La asesoría debe reservarse por horas completas.")

    def calcular_costo(self, duracion, descuento=0.0, impuesto=0.0):
        """Calcula el costo de la asesoría por hora."""
        self.validar_parametros(duracion)
        return self._ajustar_costo(self.tarifa * duracion, descuento, impuesto)

    def descripcion(self):
        """Describe el tema de la asesoría y quién la presta."""
        return f"Asesoría {self.nombre}, a cargo de {self.especialista}"


class Reserva(Entidad):
    """Relaciona un cliente con un servicio y controla su estado."""

    def __init__(self, identificador, cliente, servicio, duracion):
        super().__init__(identificador, f"Reserva {identificador}")
        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.estado = "Pendiente"
        self.fecha = datetime.now().strftime("%Y-%m-%d %H:%M")

    def confirmar(self):
        """Confirma una reserva que todavía está pendiente."""
        if self.estado != "Pendiente":
            raise OperacionNoPermitidaError("Solo se puede confirmar una reserva pendiente.")
        self.estado = "Confirmada"
        logging.info("Reserva %s confirmada.", self.identificador)

    def cancelar(self):
        """Cancela una reserva pendiente o confirmada."""
        if self.estado not in ("Pendiente", "Confirmada"):
            raise OperacionNoPermitidaError("Esta reserva ya no se puede cancelar.")
        self.estado = "Cancelada"
        logging.info("Reserva %s cancelada.", self.identificador)

    def procesar(self, descuento=0.0, impuesto=0.0):
        """Calcula el total de una reserva confirmada."""
        if self.estado != "Confirmada":
            raise OperacionNoPermitidaError("La reserva debe estar confirmada para procesarla.")
        if not self.servicio.disponible:
            raise ServicioNoDisponibleError("El servicio no está disponible.")
        try:
            total = self.servicio.calcular_costo(self.duracion, descuento, impuesto)
        except Exception as error:
            logging.exception("No se pudo calcular la reserva %s.", self.identificador)
            raise DatoInvalidoError("No se pudo calcular el costo de la reserva.") from error
        else:
            self.estado = "Procesada"
            logging.info("Reserva %s procesada por $%.2f.", self.identificador, total)
            return total
        finally:
            logging.info("Finalizó el intento de procesamiento de la reserva %s.", self.identificador)

    def descripcion(self):
        """Resume el cliente, el servicio y el estado de la reserva."""
        return f"{self.identificador}: {self.cliente.nombre} - {self.servicio.nombre} ({self.estado})"
