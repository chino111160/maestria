# Tus Heltec reales en TU ChirpStack (pila `l10` del banco) con una pasarela física

Así los nodos se unen a **tu** servidor (`http://localhost:8089`), no al del docente, y las medidas quedan en tu MQTT local. `reto2_registro.py` las lee sin `--host`.

**Requisito que no depende de ti:** una pasarela física que apunte a tu PC. En el laboratorio solo está la HT-M7603 común (Gateway EUI `40d63cfffe8411db`), que hoy sirve a todo el curso desde `192.168.8.101`. **Redirigirla deja sin servicio a los demás**: solo con permiso del docente, o con una pasarela que te preste.

## Probado el 25-nov-2026 (en casa)
- `docker-compose.puerto1700.yml` publica el UDP 1700 del puente de pasarelas sin tocar el compose del banco, que es un repositorio de terceros. La pasarela virtual del banco sigue entrando por la red interna.
- `prueba_udp1700.py` envió un PUSH_DATA con una pasarela falsa a `127.0.0.1:1700`. El puente respondió con PUSH_ACK y publicó `us915_1/gateway/0000000000000001/event/stats`.
- El cortafuegos de Windows ya tiene una regla de entrada que permite UDP a `com.docker.backend.exe` en el perfil Público. Es el proceso que atiende los puertos publicados, así que probablemente no haga falta una regla propia.
- **Sin probar:** que la HT llegue a tu PC por la LAN del laboratorio y que el JoinAccept (descendente) vuelva bien a través del proxy UDP de Docker Desktop.

## 1. En casa: arrancar y registrar (todo en `localhost:8089`)
Arranca el banco (`Practicas-Banco-Deet\iniciar.cmd`) y, desde esta carpeta, la pila `l10` con el puerto:

```powershell
docker compose -p l10 -f ..\Practicas-Banco-Deet\tablero\run\pc\l10\docker-compose.yml -f docker-compose.puerto1700.yml up -d
```

En tu ChirpStack:
1. **Pasarela:** Gateways → Add gateway → Gateway ID `40d63cfffe8411db`, nombre `HT-M7603 laboratorio`.
2. **Perfil:** Device profiles → Add. Región US915, *Region configuration* `us915_1`, MAC 1.0.4, RP002-1.0.3, OTAA. En *Codec*, el mismo JavaScript que el perfil del banco (Listado L10.4).
3. **Aplicación:** Applications → Add → `Heltec reales`.
4. **Dispositivos**, con **la misma AppKey que ya llevan grabada**, para no tener que volver a cargar las placas:

| Nombre | DevEUI | De dónde sale la AppKey |
|---|---|---|
| `nodo2` | `1051DBFFFE51B28C` | La de su dispositivo en el ChirpStack del docente (*OTAA keys*), o `nodos_pio/credenciales/nodo2/credenciales.h` |
| `nodo1` | `9C139EFFFEA07124` | `nodos_pio/credenciales/nodo1/para_chirpstack.txt` |

La AppKey se pega en la pestaña *OTAA keys*. No la muestres en capturas.

## 2. En el laboratorio
1. **Permiso del docente** y, si vas a redirigir la HT común, **foto de su configuración original** (servidor `192.168.8.101`, puertos), para devolverla tal cual.
2. **PC en la misma LAN que la pasarela**, mejor por cable. Si la Wi-Fi aísla a los clientes, la HT no llega al PC. Con `ipconfig`, anota la IP del PC (será `192.168.8.x`) y no cambies de red durante la sesión.
3. **Prueba previa desde otro equipo de la LAN**, si tienes uno: `python prueba_udp1700.py <IP del PC>` debe dar PUSH_ACK. Si da error, es el cortafuegos o el aislamiento de la red. Regla explícita, en PowerShell como administrador:
   `New-NetFirewallRule -DisplayName "LoRa UDP 1700" -Direction Inbound -Protocol UDP -LocalPort 1700 -Action Allow`
4. **En la web de la HT:** servidor = IP del PC; puertos *up* y *down* = 1700; deja US915 y la sub-banda 2 como están.
5. **Tu ChirpStack → Gateways:** la HT debe salir *online* en menos de 1 min. Si no sale, mira `docker logs -f l10-gateway-bridge`:
   - si no hay paquetes de `40d63cfffe8411db`, el problema es la red o el cortafuegos;
   - si los hay, revisa la región.
6. **Nodos:** pulsa **RST** en cada uno. La sesión que tenían es del servidor del docente; al reiniciarse, el nodo pide el *join* y ahora responde el tuyo. En el registrador debe salir `JoinAccept OK`, y en tu ChirpStack, el evento `join`.
7. **Medir:** `..\.venv\Scripts\python.exe ..\reto2_registro.py --punto "P1 3 m SF7" --duracion 420 --a 1051DBFFFE51B28C --b 9C139EFFFEA07124 --gw 40d63cfffe8411db`. Usa el MQTT local (`tab-broker`), así que no hace falta `--host`.

## 3. Al terminar (obligatorio si usaste la HT común)
1. **Devuelve la HT a `192.168.8.101`** con la configuración de la foto y comprueba con el docente que vuelve a estar *online* en su servidor.
2. Pulsa RST en tus nodos para que se unan otra vez al servidor del docente.
3. Para apagar tu pila: `..\Practicas-Banco-Deet\iniciar.cmd parar`.
