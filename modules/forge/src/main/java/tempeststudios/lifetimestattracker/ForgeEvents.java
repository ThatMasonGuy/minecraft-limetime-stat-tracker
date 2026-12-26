package tempeststudios.lifetimestattracker;

import java.util.function.Consumer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;

// Only registration needs to know the bus generation. Some event classes
// became interfaces in later games. Never resolve the old bus on those games.
final class ForgeEvents {
    static <T> void listen(Class<T> type, Consumer<T> action) {
        register(type, action, false);
    }

    static void endTick(Class<?> type, Runnable action) {
        register(type, ignored -> action.run(), true);
    }

    private static <T> void register(Class<T> type, Consumer<T> action, boolean tick) {
        try {
            // Newer tick interfaces expose BUS only on the nested Post event.
            Class.forName("net.minecraftforge.eventbus.api.bus.EventBus");
        } catch (ClassNotFoundException earlierBus) {
            Legacy.register(type, action, tick);
            return;
        }
        try {
            Class<?> event = tick ? Class.forName(type.getName() + "$Post") : type;
            var field = event.getField("BUS");
            field.getType().getMethod("addListener", Consumer.class).invoke(field.get(null), action);
        } catch (ReflectiveOperationException failure) {
            throw new IllegalStateException("Cannot register Forge event " + type.getName(), failure);
        }
    }

    private static final class Legacy {
        @SuppressWarnings({"unchecked", "rawtypes"})
        static <T> void register(Class<T> type, Consumer<T> action, boolean tick) {
            Consumer<T> callback = event -> {
                if (!tick || ((TickEvent) event).phase == TickEvent.Phase.END) action.accept(event);
            };
            MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, (Class) type, (Consumer) callback);
        }
    }
}
