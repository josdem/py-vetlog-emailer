#  Copyright 2026 Jose Morales contact@josdem.io
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.

from .config import Settings, get_settings


class EmailTemplate:
    def __init__(self) -> None:
        self.settings: Settings = get_settings()

    def get_body(self, language: str = "es") -> str:
        if language == "en":
            return (
                f"{self.settings.DOCTOR_INFO}\n\n"
                "Please notice the vaccines stock file as attachment and use those "
                "quantities in case we need to buy vaccines in this month.\n\n"
                "Let me know if any questions.\nThank you!\nhttps://vetlog.org/"
            )

        return (
            f"{self.settings.DOCTOR_INFO_ES}\n\n"
            "Favor de considerar las cantidades del archivo adjunto para cualquier "
            "pedido de vacunas que se necesite durante el mes.\n\n"
            "Déjanos saber si tienes alguna duda.\n¡Gracias!\nhttps://vetlog.org/"
        )

    def get_subject(self, language: str = "en") -> str:
        if language == "en":
            return "Vaccine Stock Update"
        return "Actualización de Existencias de Vacunas"
