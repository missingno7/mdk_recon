extern int __stdcall DirectDrawCreate(void*,void*,void*);
extern int __stdcall DirectSoundCreate(void*,void*,void*);
extern int __stdcall DirectInputCreateA(void*,unsigned,void*,void*);
int __stdcall WinMain(void *instance, void *previous, char *line, int show)
{
    void *obj;
    DirectDrawCreate(0,&obj,0);
    DirectSoundCreate(0,&obj,0);
    return DirectInputCreateA(instance,0x300,&obj,0);
}
