/* Inferred path: share/wintime.c. */
__declspec(dllimport) unsigned int __stdcall timeGetTime(void);

unsigned int time_ms(void)
{
    return timeGetTime();
}
