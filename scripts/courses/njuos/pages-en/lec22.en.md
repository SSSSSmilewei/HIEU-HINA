> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 22 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 22: Devices and Device Drivers

### 22.1 I/O Devices: The Interface to the Physical World

With this lecture the course enters the persistence part, and the protagonists are input/output devices — the computer you actually "see". The CPU and memory hide invisible inside the case, while the screen, keyboard, disk, printer, and camera are the computer users perceive. I/O devices are the bridge between "computation" and the "physical world": they let the computer sense the outside (eyes and ears) and act upon it (hands).

Strip away the mechanical and electrical details, and any I/O device is "an interface or controller that exchanges data with the CPU" — in essence, a few groups of wires with agreed-upon functions (registers), which the CPU reads from or writes to via handshake signals. Once an address decoder assigns these registers addresses, the CPU can talk to the device directly with instructions, and two addressing schemes coexist: PIO uses dedicated in/out instructions over a separate port address space; the more mainstream MMIO (memory-mapped I/O) maps the registers into the memory address space so ordinary load/store instructions reach them. GPIO is the minimalist example: reading and writing one memory address reads and writes a pin's logic level (Logic 1 = 3.3 V) — that is genuinely all it takes to light an LED on a Raspberry Pi. Devices can also send interrupts to the CPU, the other half the operating system must handle. Start with three classic devices; the registers of the UART serial port ("COM1") live around port 0x3f8, and /dev/ttyS0 is exactly this device:

```c
#define COM1 0x3f8
static int uart_init() {
  outb(COM1 + 2, 0);   // controller-specific details
  outb(COM1 + 3, 0x80);
  outb(COM1 + 0, 115200 / 9600);
  ...
}
static void uart_tx(AM_UART_TX_T *send) {
  outb(COM1, send->data);  // write a register
}
static void uart_rx(AM_UART_RX_T *recv) {
  recv->data = (inb(COM1 + 5) & 0x1) ? inb(COM1) : -1;  // read a register
}
```

outb and inb simply write one byte to a port and read one byte from it: uart_init configures the controller, uart_tx sends one byte, uart_rx first checks the status register (bit 0 of register 5) before deciding whether data has arrived. The keyboard controller (the IBM PC/AT 8042) plays the same tune: data at port 0x60, status and commands at 0x64; writing 0xED to the command port controls the LEDs, and 0xF3 sets the key-repeat rate. Disks are a little richer: the ATA-interface IDE drives lay their registers at 0x1f0–0x1f7 (secondary at 0x170–0x177), and reading a sector means writing the sector count, sector number and cylinder, drive select, and the read command to their ports in order, then hauling 512 bytes back from the data port:

```c
void readsect(void *dst, int sect) {
  waitdisk();
  out_byte(0x1f2, 1);          // sector count (1)
  out_byte(0x1f3, sect);       // sector
  out_byte(0x1f4, sect >> 8);  // cylinder (low)
  out_byte(0x1f5, sect >> 16); // cylinder (high)
  out_byte(0x1f6, (sect >> 24) | 0xe0); // drive
  out_byte(0x1f7, 0x20);       // command (read)
  waitdisk();
  for (int i = 0; i < SECTSIZE / 4; i ++)
    ((uint32_t *)dst)[i] = in_long(0x1f0); // data
}
```

This code deserves a long stare: "reading the disk" is nothing but writing commands to a few ports in an agreed order, then reading a stream of bytes from the data port. Printers and cameras follow the same model: a printer interprets a byte stream as text and graphics on paper; a UVC-compliant camera negotiates formats and frame rates over a standard protocol and streams compressed frames back — what is exchanged, always, is a stream of bytes.

The history of printers shows the power of this abstraction best: PostScript is a programming language that describes page layout, "compiled" by typesetting software (LaTeX, for example); the printer's firmware is itself an interpreter that executes the program instruction by instruction, turning the byte stream into dots of ink on paper; PDF is precisely PostScript's improved descendant. Today's wireless printing speaks IPP (the protocol behind AirPrint), yet from the operating system's point of view it is still bytes written into a file descriptor.

### 22.2 DMA, Interrupts, and Polling

Byte-by-byte hauling is far too slow for block devices like disks. A DMA (Direct Memory Access) controller is "a coprocessor that only executes memcpy" — a genuine early multiprocessor system, except the coprocessor's program is hard-wired: the CPU writes the source address, destination address, and length into its channel registers; it moves the data between device and memory by itself and notifies the CPU when done, freeing the CPU enormously. The remaining synchronization problem has two answers: the CPU repeatedly reads the device's status register until it is ready (polling), or the device raises an interrupt when finished and the operating system saves the context, runs the interrupt handler, and resumes. The trade-offs:

| Synchronization | How it works | Cost |
| --- | --- | --- |
| Polling | the CPU re-reads the status register | simple and reliable, but busy-waiting burns CPU cycles |
| Interrupt | the device notifies the CPU on completion | the CPU can do other work, but context saving must be paid |
| DMA + interrupt | the copy is offloaded; an interrupt on completion | the standard for fast block devices |

Beyond DMA, devices themselves are evolving into "another computer": GPUs and NPUs can execute kernels, yet their code and data are still prepared by the CPU and moved by DMA, and their control commands remain byte streams to a "canonical device". The buses connecting devices evolve too: the ISA bus of the IBM PC/AT only registered and forwarded addresses — the CPU really saw just one I/O device, the bus; today's PCIe attaches directly to the CPU with its own DMA and message-signaled interrupts (a PCIe 6.0 x16 link carries on the order of a hundred GB/s and even supplies power), and graphics cards, network cards, and NVMe drives all plug straight into it; CXL, built on the PCIe physical layer, goes further and lets devices share memory directly — a "device" can be memory on another computer, reshaping the memory hierarchy of the data center. One glance at lspci shows the devices directly attached to your machine.

### 22.3 Device Drivers: The Library of a Device

How should an application access a device? The operating-system designer's answer: it should not. Access implies sharing, sharing demands synchronization, synchronization breeds bugs; and come to think of it, the CPU and memory are "I/O devices" too — if they can be virtualized, so can devices. UNIX's unifying abstraction is "Everything is a file": a file descriptor was always "a pointer to an operating-system object"; now devices become objects too, operated through the same read, write, and ioctl.

The piece of kernel code that "translates" system calls into register operations the device understands is the device driver — ordinary kernel code, in effect the device's own library. Linux defines this "interface after device virtualization" as struct file_operations:

```c
struct file_operations {
    struct module *owner;
    loff_t (*llseek) (struct file *, loff_t, int);
    ssize_t (*read) (struct file *, char __user *, size_t, loff_t *);
    ssize_t (*write) (struct file *, const char __user *, size_t, loff_t *);
    ...
}
```

It is a huge struct; every field is a function pointer. What a driver does is translate system calls such as read and write into data the device understands — adding buffering or format conversion where needed, or even mmap on top of a canonical device. It is ordinary kernel code: you can implement one yourself, or read how /dev/null and /dev/ptmx are implemented in the Linux source.

But a device is more than data — it has configuration: a printer's paper-jam reporting and automatic binding, a keyboard's lighting effects and macro programming, a disk's health status and cache policy... These "non-data" features rely almost entirely on ioctl, which takes device-defined command numbers and arguments; the man page says it plainly: the arguments, returns, and semantics of ioctl() vary according to the device driver in question. Terminal line-buffering modes, the "doorbell" a GPU uses to submit rendering commands, and KVM's virtualization controls are all ioctl; the specifications stacked around it have become the classic exhibit of UNIX's "hidden specifications" burden.

String the mechanisms together: a modern GPU is a coprocessor with its own memory — userspace Mesa submits rendering commands through libdrm's ioctl wrappers while the kernel DRM module manages buffers and scheduling; a USB camera (a UVC-class device) is abstracted by the V4L2 subsystem into /dev/videoX, queried and configured with standard ioctl calls, and its video frames are mapped into user space with mmap. The motliest crew of devices finally converges into "a file (an operating-system object) that can be read, written, and controlled, implementing file_operations".

### 22.4 Takeaways

- An I/O device is "a few groups of wires with agreed functions (registers)" plus a handshake; PIO uses a separate port space and dedicated instructions, while MMIO maps registers into the memory address space reachable by ordinary memory instructions;
- Synchronization with devices: polling reads status, interrupts let the device speak first; DMA offloads the copy to a hard-wired coprocessor — fast block devices want both;
- A device driver is the device's "library": ordinary kernel code that translates read/write/ioctl into sequences of register operations, hidden behind the function pointers of file_operations;
- The essence of "Everything is a file" is the byte-stream abstraction: disk or camera, in the operating system's eyes every device is a readable, writable, controllable file object;
- The next lecture moves from devices to storage media, setting the stage for file systems.

### 22.5 Reading

- OSTEP Chapter 36, "I/O Devices" (free English edition);
- The official jyywiki slides for this lecture (CC BY-NC 4.0);
- The drivers/ directory of the Linux kernel: pick a real driver and read its file_operations.
