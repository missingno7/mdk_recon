/* Inferred path: share/wintime.c. */
__declspec(dllimport) unsigned long __stdcall timeGetTime(void);

unsigned long time_ms(void)
{
    return timeGetTime();
}
