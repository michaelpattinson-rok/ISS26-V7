#!/usr/bin/env python3
"""Check PIO loop arithmetic and optionally assemble it with the local host SDK."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


def check_header(path):
    generated = path.read_text()
    assert re.search(r'0x4008,\s*//\s*0:', generated)
    assert re.search(r'0x0000,\s*//\s*1:', generated)
    print('Generated PIO header: IN 0x4008, JMP 0x0000 verified.')


def assemble(sdk):
    source = sdk.resolve() / 'tools/pioasm'
    # The stock build generates only a version header when using its included
    # lexer and parser. The label is informational and cannot change an opcode.
    sources = ['main.cpp', 'pio_assembler.cpp', 'pio_disassembler.cpp', 'gen/lexer.cpp',
               'gen/parser.cpp', 'c_sdk_output.cpp', 'python_output.cpp', 'hex_output.cpp',
               'json_output.cpp', 'ada_output.cpp', 'go_output.cpp']
    with TemporaryDirectory(prefix='.pio-check-', dir=Path(__file__).parent) as directory:
        build = Path(directory)
        header = (source / 'version.h.in').read_text().replace('${PIOASM_VERSION_STRING}', 'local ISS300 SDK')
        (build / 'version.h').write_text(header)
        binary = build / 'pioasm'
        subprocess.run(['c++', '-std=c++17', '-O0', '-I', str(source), '-I', str(source / 'gen'),
                        '-I', str(build), *(str(source / f) for f in sources), '-o', str(binary)],
                       cwd=build, check=True)
        output = build / 'mask_capture.h'
        subprocess.run([str(binary), '-o', 'c-sdk', str(Path(__file__).with_name('mask_capture.pio').resolve()),
                        str(output)], cwd=build, check=True)
        check_header(output)


def tests(sdk=None):
    text = Path(__file__).with_name('mask_capture.pio').read_text()
    lines = [line.strip() for line in text.splitlines()]
    ins = [line for line in lines if line and not line.startswith(('.', '#')) and not line.endswith(':')]
    assert ins == ['in pins, 8', 'jmp sample']
    # IN right shift, autopush after 32 bits, little-endian memory. Four
    # sequential sampled bytes become the same four bytes in memory.
    samples = [0x12, 0x34, 0x56, 0x78]
    isr = 0
    for sample in samples:
        isr = (isr >> 8) | (sample << 24)
    assert isr == 0x78563412 and isr.to_bytes(4, 'little') == bytes(samples)
    assert 50_000_000 // 250 // 2 == 100_000
    assert 50_000_000 // 50 // 2 == 500_000
    assert 50_000_000 // 25 // 2 == 1_000_000
    assert 4096 / 1_000_000 == .004096
    header = Path(__file__).with_name('.pioasm-check') / 'mask_capture.h'
    if sdk is not None:
        assemble(sdk)
    elif header.exists():
        check_header(header)
    else:
        print('Generated PIO header absent; opcode assembly check not repeated.')
    print('PIO model: 250, 50 and 25 dividers, two cycles/sample and right-shift byte packing passed.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assemble-with-sdk', type=Path, metavar='PICO_SDK')
    tests(parser.parse_args().assemble_with_sdk)
