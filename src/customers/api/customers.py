from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from customers.application.create_customer import CreateCustomerUseCase
from customers.application.deactivate_customer import DeactivateCustomerUseCase
from customers.application.get_customer import GetCustomerUseCase
from customers.application.list_customers import ListCustomersUseCase
from customers.application.update_customer import UpdateCustomerUseCase
from customers.domain.errors import CustomerAlreadyExistsError, CustomerNotFoundError
from customers.schemas.customer import (
    CreateCustomerRequest,
    CustomerResponse,
    UpdateCustomerRequest,
)
from infrastructure.di import (
    get_create_customer_use_case,
    get_deactivate_customer_use_case,
    get_get_customer_use_case,
    get_list_customers_use_case,
    get_update_customer_use_case,
)
from security.api.dependencies import require_permission
from security.domain.permission import Permission
from users.domain.user import User

router = APIRouter()


def _to_response(customer) -> CustomerResponse:
    return CustomerResponse(
        id=str(customer.id),
        name=customer.name,
        email=customer.email,
        is_active=customer.is_active,
    )


@router.post("/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(
    data: CreateCustomerRequest,
    use_case: CreateCustomerUseCase = Depends(get_create_customer_use_case),
    _current_user: User = Depends(require_permission(Permission.CUSTOMER_WRITE)),
):
    try:
        return _to_response(use_case.execute(data.name, data.email))
    except CustomerAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: UUID,
    use_case: GetCustomerUseCase = Depends(get_get_customer_use_case),
    _current_user: User = Depends(require_permission(Permission.CUSTOMER_READ)),
):
    try:
        return _to_response(use_case.execute(customer_id))
    except CustomerNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/", response_model=list[CustomerResponse])
def list_customers(
    use_case: ListCustomersUseCase = Depends(get_list_customers_use_case),
    _current_user: User = Depends(require_permission(Permission.CUSTOMER_READ)),
):
    return [_to_response(customer) for customer in use_case.execute()]


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: UUID,
    data: UpdateCustomerRequest,
    use_case: UpdateCustomerUseCase = Depends(get_update_customer_use_case),
    _current_user: User = Depends(require_permission(Permission.CUSTOMER_WRITE)),
):
    try:
        return _to_response(use_case.execute(customer_id, data.name, data.email))
    except CustomerNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except CustomerAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_customer(
    customer_id: UUID,
    use_case: DeactivateCustomerUseCase = Depends(get_deactivate_customer_use_case),
    _current_user: User = Depends(require_permission(Permission.CUSTOMER_WRITE)),
):
    try:
        use_case.execute(customer_id)
    except CustomerNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
