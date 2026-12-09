def greyprint_credits(request):
    credits = 5
    if request.user.is_authenticated:
        # getattr(request.user.profile.credits, credits, 0)
        return {'credits': credits}
    else:
        return {}