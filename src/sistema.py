"""Operaciones para registrar y consultar datos en memoria."""

import logging

from excepciones import DatoInvalidoError
from modelos import Cliente, Reserva, Servicio


class SistemaGestion:
    """Mantiene las listas de clientes, servicios y reservas."""

    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def registrar_cliente(self, cliente):
        """Agrega un cliente si no existe otro con el mismo correo."""
        if not isinstance(cliente, Cliente):
            raise DatoInvalidoError("El registro requiere un objeto Cliente.")
        if any(c.correo.lower() == cliente.correo.lower() for c in self.clientes):
            raise DatoInvalidoError("Ya existe un cliente con ese correo.")
        self.clientes.append(cliente)
        logging.info("Cliente registrado: %s.", cliente.nombre)
        return cliente

    def registrar_servicio(self, servicio):
        """Agrega un servicio después de revisar su tipo y su identificador."""
        if not isinstance(servicio, Servicio):
            raise DatoInvalidoError("El registro requiere un objeto Servicio.")
        if any(s.identificador == servicio.identificador for s in self.servicios):
            raise DatoInvalidoError("Ya existe un servicio con ese identificador.")
        self.servicios.append(servicio)
        logging.info("Servicio registrado: %s.", servicio.nombre)
        return servicio

    def crear_reserva(self, identificador, cliente, servicio, duracion):
        """Crea y guarda una reserva después de revisar sus datos."""
        if cliente not in self.clientes:
            raise DatoInvalidoError("El cliente debe estar registrado.")
        if servicio not in self.servicios:
            raise DatoInvalidoError("El servicio debe estar registrado.")
        if any(r.identificador == identificador for r in self.reservas):
            raise DatoInvalidoError("Ya existe una reserva con ese identificador.")
        servicio.validar_parametros(duracion)
        reserva = Reserva(identificador, cliente, servicio, duracion)
        self.reservas.append(reserva)
        logging.info("Reserva %s creada.", identificador)
        return reserva
