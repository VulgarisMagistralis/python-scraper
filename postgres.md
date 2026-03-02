1. Install PostgreSQL:
    ```shell
    pamac install postgresql
    ```
1. Initialize database: 
    ```shell
    sudo -u postgres initdb --locale=C.UTF-8 --encoding=UTF8 -D '/var/lib/postgres/data'
    ```
1. Enable and start PostgreSQL: 
    ```shell
    sudo systemctl enable postgresql && sudo systemctl start postgresql
    ```
1. Validate status: 
    ```shell
    systemctl status postgresql
    ```
1. Create and assign super-user role for current user:
    ```shell
    sudo -u postgres psql -c "CREATE ROLE $(whoami) WITH LOGIN SUPERUSER PASSWORD NULL;"
    ```
1. Validate role status:
    ```shell
    sudo -u postgres psql -c "\du"
    ```

```shell
psql price_tracker

```