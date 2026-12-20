import json
import os
import socket
import time

CONFIG_FILE = "/sdcard/Download/Ps5/ps5_config.json"
PASTAS_BUSCA = ["/sdcard/Download", "/sdcard/Download/Ps5"]

def carregar_config():
  if os.path.exists(CONFIG_FILE):
    try:
      with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
    except Exception:
      pass
  return {"ip": "", "porta": 9020}

def salvar_config(ip, porta):
  os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
  with open(CONFIG_FILE, "w", encoding="utf-8") as f:
    json.dump({"ip": ip, "porta": porta}, f, indent=4)

def listar_payloads():
  payloads = []
  vistos = set()
  for pasta in PASTAS_BUSCA:
    if os.path.exists(pasta):
      for arquivo in os.listdir(pasta):
        if arquivo.lower().endswith((".bin", ".elf")):
          caminho = os.path.join(pasta, arquivo)
          if caminho not in vistos:
            vistos.add(caminho)
            payloads.append((arquivo, caminho))
  return sorted(payloads, key=lambda x: x[0].lower())

def enviar_payload(ip, porta, caminho_arquivo):
  nome = os.path.basename(caminho_arquivo)
  tamanho_kb = os.path.getsize(caminho_arquivo) / 1024
  print(f"\n[*] Enviando '{nome}' ({tamanho_kb:.1f} KB) para {ip}:{porta}...")

  try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
      s.settimeout(5)
      s.connect((ip, porta))
      with open(caminho_arquivo, "rb") as f:
        s.sendall(f.read())
    print(f"[SUCESSO] '{nome}' injetado no PS5!")
  except socket.timeout:
    print(
        "[ERRO] Tempo esgotado. Confira se o PS5 está na tela do loader e na"
        " mesma rede Wi-Fi."
    )
  except ConnectionRefusedError:
    print(
        f"[ERRO] Conexão recusada na porta {porta}. Tente mudar para 9020 ou"
        " 9021."
    )
  except Exception as e:
    print(f"[ERRO] Falha inesperada: {e}")

def configurar_conexao(config):
  print("\n--- Configuração do PS5 ---")
  novo_ip = input(
      f"IP do PS5 [{config['ip'] or 'ex: 192.168.1.15'}]: "
  ).strip()
  if novo_ip:
    config["ip"] = novo_ip

  nova_porta = input(f"Porta [{config['porta']}]: ").strip()
  if nova_porta.isdigit():
    config["porta"] = int(nova_porta)

  salvar_config(config["ip"], config["porta"])
  print("[OK] Configurações salvas!")
  return config

def main():
  config = carregar_config()

  while True:
    print("\n=========================================")
    print("   PS5 PAYLOAD SENDER v2.0 (Android)     ")
    print("=========================================")

    if not config["ip"]:
      config = configurar_conexao(config)

    print(f"Alvo atual: {config['ip']}:{config['porta']}")
    payloads = listar_payloads()

    print("\nPayloads encontrados (Download e Download/Ps5):")
    if not payloads:
      print("  [!] Nenhum arquivo .bin ou .elf encontrado.")
    else:
      for i, (nome, _) in enumerate(payloads, start=1):
        tamanho_kb = os.path.getsize(payloads[i - 1][1]) / 1024
        print(f"  [{i}] {nome} ({tamanho_kb:.1f} KB)")

    print("\nOpções extras:")
    print("  [C] Alterar IP ou Porta")
    print("  [R] Atualizar lista de arquivos")
    print("  [0] Sair")

    escolha = input("\nEscolha uma opção: ").strip().upper()

    if escolha == "0":
      print("Encerrando...")
      break
    elif escolha == "C":
      config = configurar_conexao(config)
    elif escolha == "R":
      continue
    elif escolha.isdigit() and 1 <= int(escolha) <= len(payloads):
      _, caminho_escolhido = payloads[int(escolha) - 1]
      enviar_payload(config["ip"], config["porta"], caminho_escolhido)
      time.sleep(1)
    else:
      print("[!] Opção inválida.")

if __name__ == "__main__":
  main()
