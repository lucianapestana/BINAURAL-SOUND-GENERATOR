# Síntese de áudio binaural em Python

Projeto experimental para gerar áudio estéreo por síntese digital: tons binaurais, variações de frequência e camadas ambientes criadas por código. Os scripts exportam principalmente WAV e, quando configurados para isso, MP3.

## O que o projeto demonstra

- Síntese de ondas senoidais e batimentos binaurais com NumPy.
- Integração da frequência instantânea para produzir varreduras suaves sem saltos de fase.
- Criação de ruído filtrado, pads e cantos de pássaros sintéticos com SciPy.
- Mistura estéreo, fades de entrada e saída e exportação de áudio.

Batimentos binaurais são uma técnica de áudio; este projeto não demonstra nem promete efeitos médicos, cognitivos ou terapêuticos.

## Requisitos

- Python 3.10 ou superior.
- Dependências Python listadas em `requirements.txt`.
- FFmpeg instalado e disponível no `PATH` para os scripts que exportam MP3.

No Windows, em um ambiente virtual:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Uso rápido

Gerar um WAV binaural alfa de sete minutos:

```bash
python binaural_beats.py --type alpha --duration 420 --out binaural_alpha.wav
```

Gerar um batimento personalizado de 12 Hz:

```bash
python binaural_beats.py --type custom --beat 12 --duration 60 --out exemplo.wav
```

Gerar uma varredura alfa de 8 a 12 Hz em MP3:

```bash
python medita_alfa_mp3.py --sweep --out alfa_sweep.mp3
```

Os programas escrevem o resultado no diretório atual, salvo indicação diferente no próprio script. Confira `python <script>.py --help` quando o script oferecer opções de linha de comando.

## Scripts

| Script | Resultado e conteúdo |
| --- | --- |
| `binaural_beats.py` | Gerador CLI de batimento fixo alfa, gama ou personalizado em WAV. |
| `binaural_hibrido_alfa_gama.py` | WAV binaural com varredura linear de 10 a 40 Hz. |
| `medita_alfa_mp3.py` | MP3 binaural alfa fixo ou com varredura de 8 a 12 Hz. |
| `medita_alfa_gama_no_pydub.py` | MP3 híbrido alfa–gama com ruído sintético; usa FFmpeg diretamente. |
| `medita_alfa_gama.py` | Variante de meditação alfa–gama com ruído sintético; usa pydub e FFmpeg. |
| `medita_alfa.py` | Binaural alfa, pads e ruído sintéticos, com exportação WAV e tentativa de MP3. |
| `realidade_alfa.py` | Binaural alfa e camadas sintéticas de ruído, pad e zumbido. |
| `floresta_alfa.py` | Binaural alfa, vento, pad e cantos de pássaros sintetizados. Não usa gravações reais de floresta. |
| `gamma_exclusivo.py` | Binaural gama com ruído de fundo, em WAV temporário e MP3. |
| `gamma_birds.py` | Binaural gama com cantos de pássaros gerados por código. |
| `medita_gamma.py` | Binaural gama modulado com pad e vento sintéticos. |
| `natura_alpha.py` | Mistura um WAV binaural com uma gravação ambiente externa informada na linha de comando. |

Alguns scripts são versões exploratórias que produzem arquivos parecidos. Os nomes e parâmetros de saída estão definidos em cada arquivo.

## Origem e licença dos áudios

Os geradores examinados constroem tons, ruído, pads e efeitos de pássaros matematicamente. Não encontrei chamadas para baixar ou carregar gravações de terceiros nesses geradores. Portanto, eles não dependem de uma biblioteca de samples externa.

`natura_alpha.py` é a exceção: recebe uma gravação ambiente externa na linha de comando. Nenhuma gravação está incluída no projeto, então a origem e a licença de um arquivo escolhido pelo usuário não podem ser verificadas aqui. Para usar essa mistura, forneça uma gravação própria ou um arquivo cuja licença permita o uso pretendido e mantenha a atribuição exigida pela licença.

Os arquivos de áudio já existentes são resultados gerados e ficam fora do Git pelo `.gitignore`. A inspeção do código indica síntese para a maioria dos resultados, mas não é possível provar a procedência histórica de cada arquivo apenas pelo nome ou metadados. Se algum deles tiver sido criado usando material externo fora dos scripts atuais, verifique a licença desse material antes de redistribuí-lo.

## Arquivos ignorados

Áudios em `sons/` e arquivos WAV/MP3 na raiz são ignorados para evitar adicionar resultados grandes ao repositório. Para publicar uma demonstração, prefira um link para uma amostra hospedada com os direitos de distribuição confirmados.
