# Pineapple OS

> Sistema operacional Pineapple OS. `mak-os` é apenas o nome do repositório GitHub, não o nome do produto.

O Pineapple OS é um sistema desktop com interface, sessão, instalador, identidade e componentes próprios, mantendo compatibilidade com aplicações Linux.

**Base:** Debian/Ubuntu (live-build) · **Interface:** GTK4 + Wayland · **Linguagens:** Rust, C, Python

## Características

- **Boot estilo Apple**: fundo `#c2bec2` + abacaxi de contorno (mordida à
  direita, levemente inclinado) — GRUB invisível, boot direto.
- **Login estilo macOS**: wallpaper escurecido, relógio, avatar do usuário e
  campo de senha (SDDM).
- **Kernel panic por PowerBook ID**: o sistema só inicia com o argumento de
  boot `-pineapplepowerbookid=<ID>` (ID válido de `ids.txt`); sem ele, o
  kernel entra em panic estilo macOS.
- **Volume PNFS obrigatório**: fora do modo live, o boot também exige um volume
  de dados PNFS nativo via `-pineapplefs=<dev>` (ou detectado
  no `/etc/fstab`); sem ele → kernel panic (como o macOS exige APFS).
- **Logs de boot silenciosos** (`quiet loglevel=0`), como no macOS.
- **Wallpapers**: High Sierra (dunas), Catalina **dinâmico** (troca conforme
  o horário, via daemon `pineapple-wallpaper`) e Sequoia.
- **PNFS — Pineapple Native File System**: sistema de arquivos próprio do kernel,
  com recursos estilo **APFS/HFS+** — `._*` AppleDouble, metadados,
  snapshots, clones copy-on-write, arquivos esparsos "expandidos", case-
  insensitive, checksums e a pasta `_PINEAPPLE` em .zip (como o macOS).
- Interface fluida com aceleração por GPU; barra superior, Dock, Launchpad,
  Mission Control e gestos de touchpad estilo macOS.
- Modo Claro e Escuro, temas e ícones próprios.
- IA integrada (Ollama) como assistente local, com voz (STT/TTS offline).
- Instalador gráfico próprio (**Orchard**, Rust + GTK4), `.deb` e repositório apt próprio com OTA.
- Suporte nativo a Flatpak, AppImage, Wine, Darling e Waydroid.
- **ISOs amd64 (Intel/AMD x86-64) e ARM64** planejadas/geradas por CI quando os builds correspondentes passam; ARM64 usa atualmente a base de kernel/boot padrão da distribuição e ainda é experimental.

## Estrutura

```
PineappleOS/
├── Desktop/       # Shell do sistema (barra superior + session manager)
├── Dock/          # Componente do dock (biblioteca GTK4)
├── Canopy/        # Gerenciador de arquivos
├── Launcher/      # Lançador de aplicativos
├── Launchpad/     # Grade de aplicativos estilo macOS
├── Mission/       # Mission Control + Spaces
├── Gestures/      # Gesto de 3 dedos (libinput)
├── AI/            # Integração com Ollama (assistente local)
├── Settings/      # Aplicativo de configurações
├── Store/         # Loja de aplicativos
├── Themes/        # Temas GTK + wallpapers (High Sierra/Catalina/Sequoia)
├── Icons/         # Conjunto de ícones próprio (gerado por script)
├── Filesystem/    # PNFS nativo + recursos APFS/HFS+ (snapshots, clones, checksums)
├── Installer/     # live-build, GRUB, Plymouth, SDDM, schemas, systemd, initramfs
├── Orchard/       # instalador próprio (motor Rust + UI GTK4/GLS Render)
├── Kernel/        # Fonte integrado e identidade do OEM-X Kernel
├── Apps/          # Aplicativos nativos (Python/GTK4) + daemon de wallpaper
├── Compatibility/ # Flatpak, AppImage, Wine, Darling, Waydroid
├── Scripts/       # Scripts de build, install, testes e geração de imagens
├── tests/         # Suíte de testes (unittest)
├── Documentation/ # Documentação técnica
├── ids.txt        # PowerBook IDs válidos (obrigatório no boot)
└── .github/       # CI (GitHub Actions) — inclui build da ISO x64
```

## Aplicativos nativos

| Aplicativo   | Linguagem | Descrição                       |
|--------------|-----------|---------------------------------|
| Pineapple Canopy    | Rust/GTK4 | Gerenciador de arquivos         |
| Pineapple Terminal | Rust/GTK4 | Terminal (VTE)                  |
| Pineapple Store    | Rust/GTK4 | Loja de aplicativos             |
| Pineapple Settings | Python    | Configurações do sistema        |
| Pineapple Monitor  | Python    | Monitor de recursos             |
| Pineapple Notes    | Python    | Notas com sincronização local   |
| Pineapple Photos   | Python    | Visualizador de fotos           |
| Pineapple Browser  | Python    | Navegador (WebKitGTK)           |
| Pineapple Music    | Python    | Player de música                     |
| Pineapple Calc     | Python    | Calculadora                          |
| Central Controle | Python | Controles rápidos (brilho, som, rede) |
| Notificações | Python    | Central de notificações (D-Bus)      |
| Wallpaper (daemon) | Python | Papel de parede dinâmico estilo Catalina |

## Boot e PowerBook ID

1. GRUB (fundo claro + abacaxi) carrega o kernel com
   `quiet loglevel=0 splash` e `-pineapplepowerbookid=<ID>`.
2. O initramfs **valida o ID** em `ids.txt`; se ausente/inválido → kernel panic.
3. Plymouth mostra o abacaxi + barra de progresso.
4. systemd inicia o `pineappleos-session.target` (compositor + shell + dock).

Para a ISO, defina o ID no build:

```bash
POWERBOOK_ID=SEU_ID ./Scripts/build-iso.sh
```

> **Sobre o kernel**: o Pineapple OS compila a árvore-fonte oficial armazenada no
> repositório com o código OEM-X integrado. A identidade exposta é **OEM-X**.
> Leia [Kernel/README.md](Kernel/README.md) para os detalhes.

## Requisitos para build

- Linux (Debian 12+ ou Ubuntu 24.04+ recomendados)
- `live-build`, `debootstrap`, `gtk4`, `meson`, `ninja`, `cargo`
- Para a interface: `libgtk-4-dev`, `libgtk-4-layer-shell-dev`, `pkg-config`

## Arquiteturas

- **amd64 / x86-64:** alvo principal, incluindo processadores Intel e AMD; utiliza o kernel OEM-X e o fluxo de boot customizado.
- **arm64 / AArch64:** alvo experimental de ISO, com kernel e boot EFI padrão da distribuição por enquanto. Os componentes OEM-X específicos de x86 ainda não foram portados.

## Build rápido

```bash
make build                          # ícones + backgrounds + wallpapers + apps
./Scripts/build.sh                  # compila o shell e os apps
POWERBOOK_ID=SEU_ID ./Scripts/build-iso.sh  # gera a ISO live (live-build)
./Scripts/build-debs.sh             # gera pacotes .deb em dist/
./Scripts/setup-repo.sh             # cria repositório apt assinado
./Scripts/pineapple-update.sh       # atualização OTA (pineapple-os-*)
./Scripts/setup-boot-themes.sh      # aplica GRUB/Plymouth/SDDM + PowerBook check
```

> A CI possui build x86-64 e o novo build ARM64 experimental. A publicação como artefato depende da conclusão e validação de cada workflow.

## Instalação

1. Grave a ISO em um pendrive: `dd if=pineappleos.iso of=/dev/sdX bs=4M status=progress`
2. Inicialize pelo pendrive (informe o `-pineapplepowerbookid=<ID>` se exigido)
   e escolha "Instalar Pineapple OS".
3. Siga o instalador gráfico (Orchard).
4. Após instalar, defina o PowerBook ID em `/etc/default/grub` (veja
   `Scripts/setup-powerbook-check.sh`).

### Primeiro início

No primeiro login, o Pineapple abre automaticamente o assistente
`pineapple-setup`: boas-vindas, rede, privacidade e conclusão. Ele grava um
marcador em `~/.config/pineappleos/first-run-complete` e não reaparece nos
inícios seguintes. As mesmas opções continuam disponíveis em Preferências do
Sistema.

## Contribuir

Veja [Documentation/ARCHITECTURE.md](Documentation/ARCHITECTURE.md) e
[Documentation/CONTRIBUTING.md](Documentation/CONTRIBUTING.md).

Para a evolucao da navegacao e da estrutura de pastas mac-like, consulte
[Documentation/MACLIKE_ARCHITECTURE.md](Documentation/MACLIKE_ARCHITECTURE.md).

## Licença

Open source — veja o arquivo `LICENSE` na raiz do repositório.
