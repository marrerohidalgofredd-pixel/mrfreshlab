# Tradesyncer — alcance verificado el 29 de septiembre de 2026

Documentación oficial consultada:

- https://help.tradesyncer.com/en/articles/13905214-copy-trading-essentials — servicio cloud que observa eventos de la cuenta líder y replica según la configuración de sus seguidoras.
- https://help.tradesyncer.com/en/articles/16102181-how-to-set-up-tradesyncer — configuración de conexiones, contratos, líder y cockpit.
- https://help.tradesyncer.com/en/articles/12332830-how-to-create-and-manage-copy-trading-groups — grupos con líder y seguidoras; una seguidora pertenece a un grupo.
- https://help.tradesyncer.com/en/articles/16102186-how-does-trade-copying-work — ratios y copia entre contratos estándar/micro.

Decisión de implementación: modelo interno PAPER y referencia manual de preparación. No hay API de ejecución directa documentada en estas páginas que justifique implementar llamadas de MRFRESH a Tradesyncer. No confundir Tradesyncer con tradesync.com, que es otro servicio.

No se conectaron brokers, no se configuró el servicio externo y no se enviaron órdenes. El soporte concreto de cada broker y las reglas de firma deberán verificarse al implementar su adaptador.
