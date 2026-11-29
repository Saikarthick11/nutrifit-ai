"""Conversational turns never create or overwrite tracking data."""
import re
from extraction import question


def conversational_reply(text, previous=None, scope='tracking', status='draft'):
    t=' '.join(re.sub(r"[^a-z0-9' ]", ' ', text.lower()).split())
    greeting=t in {'hi','hello','hellp','hey','hey there','hello there','good morning','good afternoon','good evening','hi nutrifit','hello nutrifit'}
    thanks=t in {'thanks','thank you','thank you so much','thanks a lot','thankyou'}
    help_request=t in {'help','help me','what can you do','how does this work','how do i use this','what do you do','what','huh',"i don't understand",'i dont understand'}
    social=t in {'how are you','how are you doing',"how's it going"}
    if not any((greeting,thanks,help_request,social)): return None
    lead="Hi! I'm NutriFit, your food and activity assistant." if greeting else "You're welcome!" if thanks else "I'm here and ready to help!" if social else "Of course—let me help."
    if scope!='tracking':
        suggestion='Try “Compare my protein with the previous week.”' if scope=='weekly' else 'Try “What did I eat yesterday?”'
        return lead+' Ask me about your saved meals, nutrition or workouts. '+suggestion
    if previous and previous.intent in ('meal_log','workout_log','mixed_log'):
        pending=question(previous)
        if pending: return lead+' We can pick up where we left off. '+pending
        if status=='nutrition': return lead+' Your meal details are still here. Review the suggested food matches and portions below, then we can save it.'
        return lead+' Your entry is ready to review. Choose Confirm and save when everything looks right.'
    return lead+' What would you like to track today? You can tell me what you ate or how you exercised, and I’ll help with the details. To explore saved meals or trends, choose Questions or Weekly insights above.'
