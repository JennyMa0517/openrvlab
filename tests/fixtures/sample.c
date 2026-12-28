/* Tiny project-controlled sample used to generate ELF test fixtures. */

int shared_value = 42;

int add_mul(int a, int b) {
    return a * b + shared_value;
}

int _start(void) {
    return add_mul(6, 7);
}
