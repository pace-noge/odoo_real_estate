WEB_DB_NAME = odoo_development
DOCKER = docker
DOCKER_COMPOSE = $(DOCKER) compose
CONTAINER_ODOO = odoo
CONTAINER_DB = odoo-postgres
TARGETS = help start stop restart console psql logs odoo db addon

ifeq ($(firstword $(MAKECMDGOALS)),addon)
ifneq ($(word 2,$(MAKECMDGOALS)),)
ifneq ($(words $(MAKECMDGOALS)),2)
$(error Use 'make addon <addon_name>')
endif
ifneq ($(filter $(TARGETS),$(word 2,$(MAKECMDGOALS))),)
$(error Use 'make addon MODULE=<addon_name>' when the addon name matches a Make target)
endif
ifneq ($(origin MODULE),undefined)
$(error Pass the addon name once)
endif
MODULE := $(word 2,$(MAKECMDGOALS))

# Make also treats the positional addon name as a goal.
%: ;
endif
endif

export MODULE

help:
	@echo "Available params"
	@echo " start"
	@echo " stop"
	@echo " restart"
	@echo " console"
	@echo " psql"
	@echo " logs odoo"
	@echo " logs db"
	@echo " addon <addon_name>  Upgrade an addon and restart Odoo"

start:
	$(DOCKER_COMPOSE) up -d
stop:
	$(DOCKER_COMPOSE) down
restart:
	$(DOCKER_COMPOSE) restart
console:
	$(DOCKER_COMPOSE) run --rm --no-deps $(CONTAINER_ODOO) odoo shell -d "$(WEB_DB_NAME)"
psql:
	$(DOCKER_COMPOSE) exec $(CONTAINER_DB) sh -c 'exec psql -U "$$POSTGRES_USER" -d "$$1"' sh "$(WEB_DB_NAME)"

define log_target
  @if [ "$(1)" = "odoo" ]; then \
		$(DOCKER_COMPOSE) logs -f $(CONTAINER_ODOO); \
	elif [ "$(1)" = "db" ]; then \
	  $(DOCKER_COMPOSE) logs -f $(CONTAINER_DB); \
	else \
	  echo "Use 'make logs odoo' or 'make logs db'" >&2; exit 2; \
	fi
endef

logs:
	$(call log_target,$(word 2,$(MAKECMDGOALS)))

addon:
	@case "$$MODULE" in \
	  ""|*[!a-zA-Z0-9_]*) echo "Use 'make addon <addon_name>'" >&2; exit 2 ;; \
	esac
	$(DOCKER_COMPOSE) run --rm --no-deps -T $(CONTAINER_ODOO) odoo -d "$(WEB_DB_NAME)" --no-http --stop-after-init -u "$$MODULE"
	$(DOCKER_COMPOSE) restart $(CONTAINER_ODOO)

.PHONY: $(TARGETS)
