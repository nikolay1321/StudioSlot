from celery import shared_task
from django.utils import timezone
from .models import Reservation


@shared_task
def generate_equipment_checklist(reservation_id):
    reservation = (
        Reservation.objects
        .select_related("studio")
        .prefetch_related("requested_equipment")
        .filter(pk=reservation_id)
        .first()
    )

    if reservation is None:
        return "Reservation not found."

    if reservation.status != Reservation.Status.APPROVED:
        return "Reservation is not approved."

    start_time = timezone.localtime(reservation.start_at)
    end_time = timezone.localtime(reservation.end_at)

    checklist = [
        f"EQUIPMENT CHECKLIST - RESERVATION #{reservation.pk}",
        "",
        f"Studio: {reservation.studio.name}",
        f"Date: {start_time:%d %B %Y}",
        f"Time: {start_time:%H:%M} - {end_time:%H:%M}",
        "",
        "STUDIO PREPARATION",
        "[ ] Clean and prepare the rehearsal room",
        "[ ] Check lighting and electricity",
        "[ ] Test speakers and audio connections",
        "[ ] Check microphones and cables",
        "",
        "REQUESTED EQUIPMENT",
    ]

    equipment = list(reservation.requested_equipment.all())

    if equipment:
        for item in equipment:
            checklist.append(
                f"[ ] Prepare and test: {item.name}"
            )
    else:
        checklist.append(
            "No additional equipment requested."
        )

    checklist.extend([
        "",
        "FINAL CHECKS",
        "[ ] Confirm all equipment is working",
        "[ ] Make sure the room is ready",
        "[ ] Prepare the studio before arrival",
    ])

    reservation.equipment_checklist = "\n".join(checklist)

    reservation.save(
        update_fields=["equipment_checklist"]
    )

    return f"Checklist generated for reservation #{reservation.pk}"