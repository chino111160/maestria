// Copie este archivo a claves.h (esta en .gitignore) y rellene los datos de CADA placa (nodo-a y nodo-b).
// El DevEUI y la AppKey salen de ChirpStack (aplicacion banco-l10, dispositivo nodo-a / nodo-b). NUNCA al repositorio.
#pragma once
#include <stdint.h>
#define JOIN_EUI 0x70B3D57ED0000010ULL                  // uno por placa, el mismo que registre en ChirpStack
#define DEV_EUI  0x0000000000000000ULL                  // DevEUI de la placa (ChirpStack)
static const uint8_t APP_KEY[16] = {0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00};
