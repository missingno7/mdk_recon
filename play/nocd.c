/* Experimental overlay for tools/playbuild.py only, never part of the accepted ledger.
 * GOG's MDKD3D.EXE replaces WinMain's call of verify_cd with `mov eax, 76816h` (00402945, Q1), so the disc check
 * always passes. playbuild compiles src/main/main.c with -dverify_cd=play_disc_present to take the same branch;
 * src/main/cdcheck.c's verify_cd stays as reconstructed. */
int play_disc_present(void)
{
    return 1;
}
