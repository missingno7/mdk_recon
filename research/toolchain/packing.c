struct Layout {
    char first;
    double second;
    int third;
};
int stride(void)
{
    return sizeof(struct Layout);
}
