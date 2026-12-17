((.venv) ) jam@minotaur:/home/opencode/data/work/empyre$ sudo -u zoid6 ~zoid6/venv/bin/zoid6 --install
zoid6 --install: ACL plan applied.
Requirement already satisfied: pip in /home/zoid6/venv/lib64/python3.12/site-packages (26.3.1)
Processing /home/zoid6/dist-wheels/bed-0.5.1.dev20261123203227-py3-none-any.whl
Processing /home/zoid6/dist-wheels/bbsengine6-0.5.1.dev20261123203228-py3-none-any.whl
Processing /home/zoid6/dist-wheels/casino-0.5.1.dev20261123203229-py3-none-any.whl
Processing /home/zoid6/dist-wheels/zoid6-0.5.0.dev20261211151629-py3-none-any.whl
Processing /home/zoid6/dist-wheels/letteredolive-0.1.1.dev20261123203231-py3-none-any.whl
Processing /home/zoid6/dist-wheels/playingcarddata-0.1.0-py3-none-any.whl
Requirement already satisfied: websockets>=12.0 in /home/zoid6/venv/lib64/python3.12/site-packages (from bed==0.5.1.dev20261123203227) (17.4)
Requirement already satisfied: argcomplete in /home/zoid6/venv/lib64/python3.12/site-packages (from bbsengine6==0.5.1.dev20261123203228) (3.9.1)
Requirement already satisfied: bcrypt>=4.0 in /home/zoid6/venv/lib64/python3.12/site-packages (from bbsengine6==0.5.1.dev20261123203228) (5.1.0)
Requirement already satisfied: markdown in /home/zoid6/venv/lib64/python3.12/site-packages (from bbsengine6==0.5.1.dev20261123203228) (3.11.4)
Requirement already satisfied: psycopg[binary,pool] in /home/zoid6/venv/lib64/python3.12/site-packages (from bbsengine6==0.5.1.dev20261123203228) (3.3.10)
Requirement already satisfied: psycopg-pool in /home/zoid6/venv/lib64/python3.12/site-packages (from bbsengine6==0.5.1.dev20261123203228) (3.3.4)
Requirement already satisfied: python-dateutil in /home/zoid6/venv/lib64/python3.12/site-packages (from bbsengine6==0.5.1.dev20261123203228) (4.0.0)
Requirement already satisfied: typing-extensions>=4.6 in /home/zoid6/venv/lib64/python3.12/site-packages (from psycopg-pool->bbsengine6==0.5.1.dev20261123203228) (4.16.0)
Requirement already satisfied: psycopg-binary==3.3.10 in /home/zoid6/venv/lib64/python3.12/site-packages (from psycopg[binary,pool]->bbsengine6==0.5.1.dev20261123203228) (3.3.10)
Requirement already satisfied: tzdata in /home/zoid6/venv/lib64/python3.12/site-packages (from python-dateutil->bbsengine6==0.5.1.dev20261123203228) (2026.6)
bed is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.
bbsengine6 is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.
casino is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.
zoid6 is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.
letteredolive is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.
playingcarddata is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.
bbsengine6 0.5.1.dev20261123203228
bed 0.5.1.dev20261123203227
zoid6 0.5.0.dev20261211151629
casino 0.5.1.dev20261123203229
letteredolive 0.1.1.dev20261123203231
zoid6 --install: wheels installed.
ok   zoid6:x    /home/zoid6
ok   zoid6:rwX  /home/zoid6/venv
ok   zoid6:rwX  /home/zoid6/venv (default)
ok   zoid6:rwX  /home/zoid6/dist-wheels
ok   zoid6:rwX  /home/zoid6/dist-wheels (default)
zoid6 --install: complete.

[x] The database pool install is `zoid6d --install`, distinct from the `zoid6 --install` sysop command shown in the transcript above. `install_bank.run_install` issues the pool into `zoid6_bank` once (bd96364); tests in `src/zoid6/tests/test_zoid6_install_tops_up_pool.py` and `test_zoid6_install_bank.py`. Live check: `scripts/check-zoid6-pool-ledger.sql` in Empyre.
