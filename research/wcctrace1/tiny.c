extern int sample(int value);

int tiny(int left, int right)
{
    int sum = left + right;
    return sample(sum) + left + right;
}
