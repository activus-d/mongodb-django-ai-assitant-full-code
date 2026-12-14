# Add an AI Assistant to Django With MongoDB Agent Engine

This repository contains the completed Django app and Ivy agent for the DataCamp tutorial *Add an AI Assistant to Django With MongoDB Agent Engine*. Ivy answers support questions for Juniper & Pine, a fictional home-goods store. Django saves chats and help articles in MongoDB Atlas. Ivy runs on MongoDB Agent Engine and searches the help articles before she answers questions about the store.

| Folder | What it contains |
| --- | --- |
| `django-site/` | The Django project, chat page, database migrations, and six sample help articles. |
| `agents/django-assistant/` | Ivy's system prompt, MongoDB Search tool, and Agent Engine configuration. |

## Prerequisites

- Git and Python 3.12 or later
- A [MongoDB Atlas project](https://www.mongodb.com/cloud/atlas/register) with a Flex cluster or higher. Atlas bills Flex clusters while they exist.
- [Docker Desktop](https://www.docker.com/products/docker-desktop/), installed and running
- An [OpenRouter API key](https://openrouter.ai/settings/keys)
- The [Agent Engine CLI](https://www.mongodb.com/docs/agentengine/build/install-authenticate/), version 0.1.129, installed and signed in

On Windows, run the commands in Windows Subsystem for Linux (WSL).

## Set Up Django and Load the Articles

In Atlas, create a database user and add your current IP address to the project's IP access list. Copy the cluster's Python driver connection string. For details, see [Connect to an Atlas Cluster](https://www.mongodb.com/docs/atlas/connect-to-database-deployment/).

Clone the repository, open the Django project folder, and install its dependencies:

```bash
git clone https://github.com/activus-d/mongodb-django-ai-assitant-full-code.git
cd mongodb-django-ai-assitant-full-code/django-site
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Open `.env` in the Django project folder and set `MONGODB_URI` to your Atlas connection string. Use your database user's credentials and percent-encode reserved characters in the username or password. Leave the four `AE_` entries blank until you create the service account.

Run the included migrations, load the sample help articles, and create a Django admin account:

```bash
python manage.py migrate
python manage.py load_articles
python manage.py createsuperuser
```

In Atlas, open **Search & Vector Search** and check that `help_articles_search` is ready and queryable. The index belongs to the `help_articles` collection in the `chatsite` database.

## Deploy Ivy to Agent Engine

From the Django project folder, move to the agent folder and register the workspace:

```bash
cd ../agents/django-assistant
agentengine init
```

When prompted, select the Atlas organization and project that contain the cluster you configured for Django.

> _Warning: The `MONGODB_URI` project secret is shared by every workspace in the project. Use a dedicated Atlas project for this example if other agents rely on that secret._

From the agent folder, set the project secret to the same `MONGODB_URI` you saved for Django. Set the workspace secret to your OpenRouter API key:

```bash
agentengine secret set MONGODB_URI --project-scope
agentengine secret set LLM_API_KEY --workspace-scope
```

Run Atlas setup to let the workspace reach the cluster:

```bash
agentengine atlas setup
```

Keep the existing connection string when prompted. Select your Flex cluster if prompted, then approve the IP access list updates. Run the following command and confirm that the Atlas link shows `linked` and egress sync shows `ok`:

```bash
agentengine atlas status
```

Build and deploy Ivy from the agent folder:

```bash
agentengine build
agentengine deploy
```

In [Agent Engine](https://agentengine.mongodb.com/), open **Playground** and start a chat in the `django-assistant` workspace. Ask “How much does gift wrapping cost?” Ivy should quote $4 per order.

## Connect Django to Ivy

In the Agent Engine project's **Project Settings**, turn on **Atlas service account pairing**. From the agent folder, create the service account that Django will use:

```bash
agentengine service-account create django-chat \
  --role PROJECT_OWNER \
  --secret-expires-in 24h \
  --json
```

Save the `client_secret` when the CLI prints it. Save `atlas_service_account_id` separately for cleanup. Open `.agentengine/state.json` in the agent folder, find the `django-assistant` workspace under `registrations`, and copy its `workspace_id`.

Open `.env` in the Django project folder. Fill in the existing entries using the values from your command output and workspace registration.

| Django `.env` variable | Value |
| --- | --- |
| `AE_CLIENT_ID` | `service_account.client_id` from the terminal output |
| `AE_CLIENT_SECRET` | `client_secret` from the terminal output |
| `AE_PROJECT_ID` | `service_account.project_id` from the terminal output |
| `AE_WORKSPACE_ID` | `workspace_id` from `.agentengine/state.json`, starting with `ws-` |

From the agent folder, move back to the Django project folder and start the development server. Use `--insecure` only on your own computer:

```bash
cd ../../django-site
source .venv/bin/activate
python manage.py runserver --insecure
```

## Try the Chat

Open the [Django chat page](http://127.0.0.1:8000/) and ask “Can I return a candle I've already lit?” Ivy should explain that a lit candle can be returned only if it arrived damaged. Refresh the page to check that Django saved the messages. Select **New chat** to start a separate conversation.

To see an answer change, ask about gift wrapping and check that Ivy quotes $4 per order. In the [Django admin](http://127.0.0.1:8000/admin/), open **Help articles**, then edit **Gift wrapping** and change the price to $6. Start a new chat and ask again. If Ivy still quotes $4, wait for MongoDB Search to index the edit and retry in a new chat.

Start a new chat and ask “Do you offer a student discount?” Ivy should say she doesn't have that information. In the Django admin, go to **Help articles** and select **Add help article**. Enter `Student discounts` as the title and `Students get 10 percent off any order.` as the body. Save the article and wait for MongoDB Search to index it. Ask the same question in a new chat and check that Ivy quotes 10 percent off.

## Clean Up

Stop Django with `Ctrl+C`. In a terminal, change to the agent folder that contains `agent.yaml`. Replace `<client-id>` and `<workspace-id>` with the values you saved in the Django `.env` file before running these commands:

```bash
agentengine service-account delete <client-id>
agentengine workspace delete <workspace-id> --yes
```

In Atlas, go to SECURITY > **Project Identity & Access**, select **Applications**, and open **Service Accounts**. Revoke project access for the paired Atlas account if its saved `atlas_service_account_id` still appears. In Agent Engine's **Project Settings**, turn off **Atlas service account pairing** for the tutorial project.

If `MONGODB_URI` is dedicated to this example, run this command from the agent folder to remove the secret from the Agent Engine project:

```bash
agentengine secret delete MONGODB_URI --project-scope
```

If you created an Atlas cluster for this example, terminate it to stop cluster charges. Otherwise, remove the `chatsite` database only if it contains tutorial data you no longer need. Remove tutorial-only database users and IP access list entries. Revoke the OpenRouter key if you created it for this example.
