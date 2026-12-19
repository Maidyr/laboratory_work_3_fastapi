from datetime import datetime, timezone

from .config import Settings
from .exceptions import InvalidStatusTransitionError
from .repository import TicketRepository
from .schemas import (
    ALLOWED_TRANSITIONS,
    PRIORITY_RANK,
    Priority,
    Ticket,
    TicketCreate,
    TicketPage,
    TicketStatus,
    TicketUpdate,
)


class TicketService:
    def __init__(self, repository: TicketRepository, settings: Settings) -> None:
        self._repository = repository
        self._settings = settings

    def create_ticket(self, payload: TicketCreate) -> Ticket:
        ticket = Ticket(
            id=self._repository.next_id(),
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            status=TicketStatus.open,
            assignee=payload.assignee,
            created_at=datetime.now(timezone.utc),
        )
        return self._repository.add(ticket)

    def get_ticket(self, ticket_id: int) -> Ticket:
        return self._repository.get(ticket_id)

    def list_tickets(
        self,
        sort_by: str,
        order: str,
        page: int,
        page_size: int | None,
    ) -> TicketPage:
        if page_size is None:
            applied_page_size = self._settings.default_page_size
        else:
            applied_page_size = min(page_size, self._settings.max_page_size)

        tickets = self._repository.list_all()
        if sort_by == "priority":
            key = lambda ticket: (PRIORITY_RANK[ticket.priority], ticket.created_at, ticket.id)
        else:
            key = lambda ticket: (ticket.created_at, ticket.id)
        tickets.sort(key=key, reverse=(order == "desc"))

        total = len(tickets)
        start = (page - 1) * applied_page_size
        end = start + applied_page_size
        return TicketPage(
            items=tickets[start:end],
            total=total,
            page=page,
            page_size=applied_page_size,
        )

    def update_ticket(self, ticket_id: int, changes: TicketUpdate) -> Ticket:
        ticket = self._repository.get(ticket_id)
        data = changes.model_dump(exclude_unset=True)

        new_status = data.get("status")
        if new_status is not None and new_status != ticket.status:
            if new_status not in ALLOWED_TRANSITIONS[ticket.status]:
                raise InvalidStatusTransitionError(ticket.status, new_status)

        update_data: dict[str, object] = {}
        for field in ("description", "priority", "assignee"):
            if field in data:
                value = data[field]
                if field == "priority" and value is None:
                    continue
                update_data[field] = value
        if new_status is not None:
            update_data["status"] = new_status

        updated = ticket.model_copy(update=update_data)
        return self._repository.update(updated)

    def delete_ticket(self, ticket_id: int) -> None:
        self._repository.delete(ticket_id)
