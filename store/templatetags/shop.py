from django import template
register=template.Library()
@register.filter
def money(value):
    return '₦'+(f'{value:,.0f}' if value==int(value) else f'{value:,.2f}')
@register.simple_tag(takes_context=True)
def page_link(context,page):
    q=context['request'].GET.copy();q['page']=page
    return '?'+q.urlencode()
