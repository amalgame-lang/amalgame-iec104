/* Amalgame_Iec104.h — runtime header for the amalgame-iec104 package.
 * Forward declarations only : the implementation lives in the @c block
 * of facade.am, compiled into libamalgame-pkg-Iec104.a.
 *
 *   import Amalgame.Iec104
 *
 * Return codes : >= 0 ok, -1 timeout, -2 refused by the station, -4 bad
 * argument. Iec104.LastError(h) gives the text. */

#ifndef AMALGAME_IEC104_H
#define AMALGAME_IEC104_H

#include "_runtime.h"
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

int64_t     Amalgame_Iec104_Iec104_Connect(code_string host, int64_t port, int64_t ca, int64_t timeoutMs);
void        Amalgame_Iec104_Iec104_Close(int64_t h);
code_bool   Amalgame_Iec104_Iec104_IsUp(int64_t h);
code_string Amalgame_Iec104_Iec104_LastError(int64_t h);
int64_t     Amalgame_Iec104_Iec104_Interrogate(int64_t h, int64_t timeoutMs);
double      Amalgame_Iec104_Iec104_Value(int64_t h, int64_t ioa);
int64_t     Amalgame_Iec104_Iec104_Quality(int64_t h, int64_t ioa);
int64_t     Amalgame_Iec104_Iec104_Type(int64_t h, int64_t ioa);
int64_t     Amalgame_Iec104_Iec104_Age(int64_t h, int64_t ioa);
int64_t     Amalgame_Iec104_Iec104_Time(int64_t h, int64_t ioa);
code_string Amalgame_Iec104_Iec104_Points(int64_t h);
int64_t     Amalgame_Iec104_Iec104_Command(int64_t h, int64_t ioa, int64_t type, double value);

code_bool   Amalgame_Iec104_Iec104_ServerStart(code_string host, int64_t port, int64_t ca);
code_string Amalgame_Iec104_Iec104_ServerLastError(void);
void        Amalgame_Iec104_Iec104_ServerSet(int64_t ioa, int64_t type, double value, int64_t quality);
void        Amalgame_Iec104_Iec104_ServerAddCommand(int64_t ioa, int64_t type);
double      Amalgame_Iec104_Iec104_ServerGet(int64_t ioa);
int64_t     Amalgame_Iec104_Iec104_ServerCommandCount(void);

#ifdef __cplusplus
}
#endif

#endif /* AMALGAME_IEC104_H */
