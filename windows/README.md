# Ganoh para Windows

A automação **Ganoh Windows installer** compila a interface e empacota o servidor, Python e MongoDB. Depois de uma execução bem-sucedida, baixe o artefato GanohSetup e extraia GanohSetup.exe. Instale e abra Ganoh pelo atalho. O serviço local escuta apenas no próprio notebook. O banco e os logs ficam em `%LOCALAPPDATA%\Ganoh\data`.

Esta versão ainda exige validação de instalação e de vendas offline em Windows. O script existente `scripts/migrate_mongo.py` pode copiar o Atlas em modo somente leitura para uma base de destino nova. Antes do corte, pause as gravações na origem e use as opções `--apply --source-paused`. O destino tem de ser `ganoh_local`, com o MongoDB local rodando e a base vazia. Confira as contagens e os hashes produzidos e compare os totais exibidos no aplicativo. A migração guiada, os ajustes restantes de negócio e o acesso externo ainda precisam ser implementados ou validados.
