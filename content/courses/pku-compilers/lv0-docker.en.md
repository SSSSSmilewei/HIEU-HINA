> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv0.1. Configure Docker

Docker is an implementation of container technology, and container technology is a lightweight virtualization technology. You can simply think of a container as a virtual machine: another operating system can run in a container, and it is isolated from your host system.

Of course, containers and virtual machines are actually not the same. If you are interested, you can STFW on your own; this document will not go into detail here.

With Docker, we can conveniently perform various “environment setup” operations:

* The person responsible for configuring the environment only needs to write `Dockerfile`, and then use Docker to build an image. Everything related to the environment, including certain configurations in the system or the installed toolchain, is encapsulated in the image.
* Anyone who needs to use the environment only needs to obtain the image, create a container based on it, and then complete their work inside it. It works out of the box, requires no extra operations, and is very time-saving and labor-saving.
* If the environment is no longer needed someday, simply delete the container and image. There will be no residue and no mess, clean and hygienic.

## Install Docker

You can visit [Docker's official website](https://docs.docker.com/get-docker/) to install Docker. After installation, you may need to restart your system.

Since many other courses require using the Linux operating system to complete various operations, and many students' computers have Windows installed, everyone's computer may have a virtual machine configured with a Linux system. Considering this situation, it should be noted here: Docker supports the three major platforms Windows, macOS, and Linux, so **you can install Docker directly on your host system (rather than in a virtual machine)**.

After installation, open the system's command line:

* If you are using macOS or Linux, you can use the system's default terminal.
* If you are using Windows, you can open PowerShell.

Run:

```
docker
```

You will see Docker's help information.

## Obtaining the compiler practice image

Run the following in the system's command line:

```
docker pull maxxing/compiler-dev
```

If you are using a Linux system, the above command may require `sudo` to execute properly.

The image for the compiler practice is relatively large, but the speed of pulling the image may not be fast. To speed up pulling images from Docker Hub, you can STFW on your own and configure a Docker Hub Mirror for Docker on your system.

## Basic Usage of Docker

You can use the following command to run commands in the compiler practice Docker image:

```
docker run maxxing/compiler-dev ls -l /
```

You will see the output of the `ls -l /` command appear on the screen, which is a list of all files in the root directory of the `compiler-dev` image.

This command actually performs the following actions:

* Use the `compiler-dev` image to create a temporary container.
* Start this temporary container.
* Execute the command `ls -l /` in this temporary container.
* Shut down the container.

Here, two concepts actually come up: “image” and “container”. You can understand them as follows: the former is a hard disk with an operating system installed on it, but it is static, and you cannot directly use it to run. The latter is a computer with the hard disk installed, so it can run the corresponding operating system.

Of course, in fact, you can modify the contents of the file system inside a container, such as creating or deleting files, and the image corresponding to the container is completely unaffected. For example, if you delete files in the container and break the system, at this point you only need to delete this container and then create a new container from the image, and everything will be restored to its original state.

The command just now creates a container based on `compiler-dev`, but Docker does not delete this container. We can view all containers currently in Docker:

```
$ docker ps -a
CONTAINER ID  IMAGE                        COMMAND     CREATED         STATUS                     PORTS       NAMES
696cbe1128ca  maxxing/compiler-dev:latest  ls -l /     19 seconds ago  Exited (0) 19 seconds ago              vibrant_tharp
```

The command will list the temporary container created when we just executed `docker run`. In many cases, we only want to use the environment in the image to do some one-off work, such as using the test scripts inside to test our own compiler and then check the test results. After that, this temporary container serves no purpose. We can execute the following command to delete this container:

```
docker rm 696cbe1128ca
```

Here, `696cbe1128ca` is the container ID output by the `docker ps -a` command.

Of course, we can simplify the above operations:

```
docker run --rm maxxing/compiler-dev ls -l /
```

This command will use the `compiler-dev` image to create a temporary container, run the `ls -l /` command in it, and then delete the temporary container that was just created. If you execute `docker ps -a` again, you can see that the container just created has not been left behind.

We can also run a container in another way:

```
docker run -it --rm maxxing/compiler-dev bash
```

This command will use `compiler-dev` to create a container and execute `bash` in it—this is the default shell of many Linux distributions, that is, the command-line interface everyone sees after starting a terminal. To be able to operate in the shell, we used the `-it` parameter; this parameter enables the container's `stdin` so that we can input (`-i`), and at the same time Docker will allocate a terminal for the container (`-t`).

After executing this command, you will find that you have entered the container's shell, where you can execute any command:

```
root@e677c2d348fe:~# ls /
bin  boot  dev  etc  home  lib  lib32  lib64  libx32  media  mnt  opt  proc  root  run  sbin  srv  sys  tmp  usr  var
```

To exit, you can execute `exit` or press `Ctrl + D`. Because we added the `--rm` option, Docker will delete the container just created after you exit, so in this case be sure not to save important content in the container.

In many cases, we need to let a Docker container access files in the host system. For example, your compiler is stored in the `/home/max/compiler` directory on the host machine, and you want the Docker container to also be able to access the contents of this directory, so that you can use the test scripts in the container to test your compiler. You can execute:

```
docker run -it --rm -v /home/max/compiler:/root/compiler maxxing/compiler-dev bash
```

Compared with the previous command, this command has an additional `-v /home/max/compiler:/root/compiler` option. This option means: I want to mount the `/home/max/compiler` directory on the host machine to the `/root/compiler` directory in the container. In this way, after entering the container, we can access the `/home/max/compiler` directory on the host machine by accessing `/root/compiler`.

For other uses of Docker, please refer to [Docker's official documentation](https://docs.docker.com/engine/reference/commandline/docker/), or STFW as appropriate.

## Disclaimer

> **Warning:** Please be sure to note the following!

When MaxXing designed the `compiler-dev` image, he only considered the operation of directly using the `docker run` command to start the container and run programs in it, and **only tested this case**.

If you connect to the Docker container in other ways, for example, by installing an SSH server in the container and then connecting remotely, then we **do not guarantee** that this usage will not cause problems!

To avoid encountering more problems, we recommend that you use Docker according to the instructions in the documentation.
